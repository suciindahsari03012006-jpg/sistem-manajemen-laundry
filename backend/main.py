import os
from dotenv import load_dotenv

from retry_fallback.service import call_with_retry

from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from sqlalchemy.orm import Session
from sqlalchemy import func

from database import Base, engine, get_db, SessionLocal

from models.entities import (
    Customer,
    Order,
    Payment,
    AuditLog
)

from schemas.contracts import GradingSummary

from audit_log.tracker import tracker, LogEntry
from ai_evaluator.service import AIEvaluatorService
from presentation.routes import router as layered_router

load_dotenv()


# =========================================
# DATABASE DAN APLIKASI
# =========================================

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistem Manajemen Laundry API",
    version="1.0.0"
)

# =========================================
# GLOBAL ERROR HANDLER
# =========================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Terjadi kesalahan internal pada server."
        }
    )

# Menghubungkan Layered Architecture.
app.include_router(layered_router)

ai_evaluator = AIEvaluatorService()


# =========================================
# CORS
# =========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "").split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =========================================
# AUDIT LOG MIDDLEWARE
# =========================================

@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    response = await call_next(request)

    ip = request.client.host if request.client else "unknown"

    tracker.record_log(
        LogEntry(
            ip,
            request.url.path,
            response.status_code
        )
    )

    db = SessionLocal()

    try:
        db.add(
            AuditLog(
                ip_address=ip,
                endpoint=request.url.path,
                status_code=response.status_code,
                activity=request.method
            )
        )
        db.commit()

    except Exception:
        db.rollback()

    finally:
        db.close()

    return response


# =========================================
# HEALTH CHECK
# =========================================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "application": "Sistem Manajemen Laundry"
    }

# =========================================
# DASHBOARD
# =========================================

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return {
        "customers": db.query(
            func.count(Customer.id)
        ).scalar() or 0,

        "orders": db.query(
            func.count(Order.id)
        ).scalar() or 0,

        "revenue": db.query(
            func.coalesce(
                func.sum(Payment.amount),
                0
            )
        ).scalar() or 0,

        "active_orders": db.query(
            func.count(Order.id)
        ).filter(
            Order.status.notin_([
                "selesai",
                "diambil"
            ])
        ).scalar() or 0
    }


# =========================================
# AUDIT LOG
# =========================================

@app.get("/api/audit")
def audit(db: Session = Depends(get_db)):
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.id.desc())
        .limit(100)
        .all()
    )

    return {
        "summary": tracker.summary(),
        "database_history": [
            {
                "id": log.id,
                "ip_address": log.ip_address,
                "endpoint": log.endpoint,
                "status_code": log.status_code,
                "activity": log.activity,
                "created_at": log.created_at
            }
            for log in logs
        ]
    }


# =========================================
# AI EVALUATOR
# =========================================

@app.post(
    "/api/ai/evaluate",
    response_model=GradingSummary
)
def evaluate_order(payload: dict):
    result = call_with_retry(
        service_name="ai_evaluator",
        operation=lambda: ai_evaluator.evaluate(payload),
        fallback=lambda: {
            "grade": "C",
            "similarity_score": 0.5,
            "notes": "Evaluasi menggunakan fallback karena layanan utama mengalami gangguan."
        }
    )

    return result["data"]

# =========================================
# CLIENT SIDE RENDERING (CSR)
# =========================================

@app.get("/csr", response_class=HTMLResponse)
def csr():
    return HTMLResponse('''<!doctype html>
<html>
<head>
    <title>CSR Laundry</title>
</head>
<body>
    <h1>Dashboard CSR Laundry</h1>
    <p id="state">Memuat data...</p>
    <pre id="data"></pre>

    <script>
    fetch('/api/dashboard')
    .then(response => {
        if (!response.ok) {
            throw Error('API gagal');
        }
        return response.json();
    })
    .then(data => {
        document.getElementById('state').textContent =
            'Data berhasil dimuat';

        document.getElementById('data').textContent =
            JSON.stringify(data, null, 2);
    })
    .catch(() => {
        document.getElementById('state').textContent =
            'Gagal memuat data. Silakan coba lagi.';
    });
    </script>
</body>
</html>''')


# =========================================
# SERVER SIDE RENDERING (SSR)
# =========================================

@app.get("/ssr", response_class=HTMLResponse)
def ssr(db: Session = Depends(get_db)):
    customers = db.query(
        func.count(Customer.id)
    ).scalar() or 0

    orders = db.query(
        func.count(Order.id)
    ).scalar() or 0

    revenue = db.query(
        func.coalesce(
            func.sum(Payment.amount),
            0
        )
    ).scalar() or 0

    return HTMLResponse(
        f'''<!doctype html>
<html>
<head>
    <title>SSR Laundry</title>
</head>
<body>
    <h1>Dashboard SSR Laundry</h1>
    <p>Pelanggan: {customers}</p>
    <p>Pesanan: {orders}</p>
    <p>Pendapatan: {revenue}</p>
</body>
</html>'''
    )
