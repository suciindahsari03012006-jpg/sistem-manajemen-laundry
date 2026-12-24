
from uuid import uuid4
from retry_fallback.service import call_with_retry
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from database import Base, engine, get_db, SessionLocal
from models.entities import (
    Customer,
    LaundryServiceModel,
    Order,
    Payment,
    AuditLog
)
from schemas.contracts import (
    CustomerIn,
    CustomerOut,
    ServiceIn,
    ServiceOut,
    OrderIn,
    OrderStatusIn,
    PaymentIn,
    PaymentUpdate,
    PaymentOut,
    GradingSummary
)
from audit_log.tracker import tracker, LogEntry
from ai_evaluator.service import AIEvaluatorService
from presentation.routes import router as layered_router


# =========================================
# DATABASE DAN APLIKASI
# =========================================

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistem Manajemen Laundry API",
    version="1.0.0"
)

# Menghubungkan Layered Architecture.
app.include_router(layered_router)


# =========================================
# CORS
# =========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

ai_evaluator = AIEvaluatorService()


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
# CUSTOMER
# =========================================

@app.post(
    "/api/customers",
    response_model=CustomerOut,
    status_code=201
)
def create_customer(
    data: CustomerIn,
    db: Session = Depends(get_db)
):
    existing = db.query(Customer).filter(
        Customer.phone == data.phone
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Nomor telepon sudah terdaftar"
        )

    obj = Customer(**data.model_dump())

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return obj


@app.get(
    "/api/customers",
    response_model=list[CustomerOut]
)
def list_customers(db: Session = Depends(get_db)):
    return (
        db.query(Customer)
        .order_by(Customer.id.desc())
        .all()
    )


@app.get(
    "/api/customers/{customer_id}",
    response_model=CustomerOut
)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    obj = db.get(Customer, customer_id)

    if obj is None:
        raise HTTPException(
            status_code=404,
            detail="Pelanggan tidak ditemukan"
        )

    return obj


@app.put(
    "/api/customers/{customer_id}",
    response_model=CustomerOut
)
def update_customer(
    customer_id: int,
    data: CustomerIn,
    db: Session = Depends(get_db)
):
    obj = db.get(Customer, customer_id)

    if obj is None:
        raise HTTPException(
            status_code=404,
            detail="Pelanggan tidak ditemukan"
        )

    duplicate = db.query(Customer).filter(
        Customer.phone == data.phone,
        Customer.id != customer_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Nomor telepon sudah digunakan"
        )

    for key, value in data.model_dump().items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)

    return obj


@app.delete("/api/customers/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    obj = db.get(Customer, customer_id)

    if obj is None:
        raise HTTPException(
            status_code=404,
            detail="Pelanggan tidak ditemukan"
        )

    existing_order = db.query(Order).filter(
        Order.customer_id == customer_id
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=409,
            detail="Pelanggan memiliki riwayat pesanan dan tidak dapat dihapus"
        )

    db.delete(obj)
    db.commit()

    return {
        "message": "Pelanggan berhasil dihapus"
    }



# =========================================
# LAUNDRY SERVICES
# =========================================

# CREATE SERVICE
@app.post(
    "/api/services",
    response_model=ServiceOut,
    status_code=201
)
def create_service(
    data: ServiceIn,
    db: Session = Depends(get_db)
):
    existing = db.query(LaundryServiceModel).filter(
        LaundryServiceModel.name == data.name
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Layanan sudah terdaftar"
        )

    obj = LaundryServiceModel(**data.model_dump())

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return obj


# READ ALL SERVICES
@app.get(
    "/api/services",
    response_model=list[ServiceOut]
)
def list_services(db: Session = Depends(get_db)):
    return (
        db.query(LaundryServiceModel)
        .order_by(LaundryServiceModel.id.desc())
        .all()
    )


# READ SERVICE BY ID
@app.get(
    "/api/services/{service_id}",
    response_model=ServiceOut
)
def get_service(
    service_id: int,
    db: Session = Depends(get_db)
):
    service = db.get(LaundryServiceModel, service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Layanan tidak ditemukan"
        )

    return service


# UPDATE SERVICE
@app.put(
    "/api/services/{service_id}",
    response_model=ServiceOut
)
def update_service(
    service_id: int,
    data: ServiceIn,
    db: Session = Depends(get_db)
):
    service = db.get(LaundryServiceModel, service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Layanan tidak ditemukan"
        )

    duplicate = db.query(LaundryServiceModel).filter(
        LaundryServiceModel.name == data.name,
        LaundryServiceModel.id != service_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Nama layanan sudah digunakan"
        )

    for key, value in data.model_dump().items():
        setattr(service, key, value)

    db.commit()
    db.refresh(service)

    return service


# DELETE SERVICE
@app.delete("/api/services/{service_id}")
def delete_service(
    service_id: int,
    db: Session = Depends(get_db)
):
    service = db.get(LaundryServiceModel, service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Layanan tidak ditemukan"
        )

    existing_order = db.query(Order).filter(
        Order.service_id == service_id
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=409,
            detail="Layanan masih digunakan oleh pesanan dan tidak dapat dihapus"
        )

    db.delete(service)
    db.commit()

    return {
        "message": "Layanan berhasil dihapus"
    }



# =========================================
# ORDERS
# =========================================

@app.post("/api/orders", status_code=201)
def create_order(
    data: OrderIn,
    db: Session = Depends(get_db)
):
    customer = db.get(Customer, data.customer_id)
    service = db.get(LaundryServiceModel, data.service_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Pelanggan tidak ditemukan"
        )

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Layanan tidak ditemukan"
        )

    obj = Order(
        order_code=str(uuid4()),
        customer_id=data.customer_id,
        service_id=data.service_id,
        weight_kg=data.weight_kg,
        status="diterima",
        total_price=round(
            data.weight_kg * service.price_per_kg,
            2
        )
    )

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "id": obj.id,
        "order_code": obj.order_code,
        "customer_id": obj.customer_id,
        "service_id": obj.service_id,
        "service_name": service.name,
        "weight_kg": obj.weight_kg,
        "status": obj.status,
        "total_price": obj.total_price
    }


@app.get("/api/orders")
def list_orders(db: Session = Depends(get_db)):
    rows = (
        db.query(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.service)
        )
        .order_by(Order.id.desc())
        .all()
    )

    return [
        {
            "id": order.id,
            "order_code": order.order_code,
            "customer_id": order.customer_id,
            "customer_name": (
                order.customer.name
                if order.customer else None
            ),
            "service_id": order.service_id,
            "service_name": (
                order.service.name
                if order.service else None
            ),
            "weight_kg": order.weight_kg,
            "status": order.status,
            "total_price": order.total_price,
            "created_at": order.created_at
        }
        for order in rows
    ]


@app.get("/api/orders/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = (
        db.query(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.service)
        )
        .filter(Order.id == order_id)
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan tidak ditemukan"
        )

    return {
        "id": order.id,
        "order_code": order.order_code,
        "customer_id": order.customer_id,
        "customer_name": (
            order.customer.name
            if order.customer else None
        ),
        "service_id": order.service_id,
        "service_name": (
            order.service.name
            if order.service else None
        ),
        "weight_kg": order.weight_kg,
        "status": order.status,
        "total_price": order.total_price,
        "created_at": order.created_at
    }


@app.put("/api/orders/{order_id}")
def update_order(
    order_id: int,
    data: OrderIn,
    db: Session = Depends(get_db)
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan tidak ditemukan"
        )

    customer = db.get(Customer, data.customer_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Pelanggan tidak ditemukan"
        )

    service = db.get(LaundryServiceModel, data.service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Layanan tidak ditemukan"
        )

    new_total = round(
        data.weight_kg * service.price_per_kg,
        2
    )

    payments = db.query(Payment).filter(
        Payment.order_id == order_id
    ).all()

    if any(payment.amount < new_total for payment in payments):
        raise HTTPException(
            status_code=409,
            detail="Total pesanan baru melebihi pembayaran yang sudah tercatat"
        )

    order.customer_id = data.customer_id
    order.service_id = data.service_id
    order.weight_kg = data.weight_kg
    order.total_price = new_total

    db.commit()
    db.refresh(order)

    return {
        "message": "Pesanan berhasil diperbarui",
        "id": order.id,
        "customer_id": order.customer_id,
        "service_id": order.service_id,
        "service_name": service.name,
        "weight_kg": order.weight_kg,
        "total_price": order.total_price,
        "status": order.status
    }


@app.put("/api/orders/{order_id}/status")
@app.patch("/api/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    data: OrderStatusIn,
    db: Session = Depends(get_db)
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan tidak ditemukan"
        )

    order.status = data.status

    db.commit()
    db.refresh(order)

    return {
        "message": "Status pesanan diperbarui",
        "status": order.status
    }


@app.delete("/api/orders/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan tidak ditemukan"
        )

    db.query(Payment).filter(
        Payment.order_id == order_id
    ).delete()

    db.delete(order)
    db.commit()

    return {
        "message": "Pesanan berhasil dihapus"
    }



# =========================================
# PAYMENTS
# =========================================

# CREATE PAYMENT
@app.post(
    "/api/orders/{order_id}/payments",
    response_model=PaymentOut,
    status_code=201
)
def create_payment(
    order_id: int,
    data: PaymentIn,
    db: Session = Depends(get_db)
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan tidak ditemukan"
        )

    if data.amount < order.total_price:
        raise HTTPException(
            status_code=400,
            detail="Jumlah pembayaran kurang dari total pesanan"
        )

    payment = Payment(
        order_id=order_id,
        amount=data.amount,
        method=data.method,
        payment_status="lunas"
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment


# READ ALL PAYMENTS
@app.get(
    "/api/payments",
    response_model=list[PaymentOut]
)
def list_payments(db: Session = Depends(get_db)):
    return (
        db.query(Payment)
        .order_by(Payment.id.desc())
        .all()
    )


# READ PAYMENT BY ID
@app.get(
    "/api/payments/{payment_id}",
    response_model=PaymentOut
)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db)
):
    payment = db.get(Payment, payment_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Pembayaran tidak ditemukan"
        )

    return payment


# UPDATE PAYMENT
@app.put(
    "/api/payments/{payment_id}",
    response_model=PaymentOut
)
def update_payment(
    payment_id: int,
    data: PaymentUpdate,
    db: Session = Depends(get_db)
):
    payment = db.get(Payment, payment_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Pembayaran tidak ditemukan"
        )

    update_data = data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Tidak ada data pembayaran yang diubah"
        )

    new_amount = update_data.get(
        "amount",
        payment.amount
    )

    order = db.get(Order, payment.order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Pesanan terkait tidak ditemukan"
        )

    if new_amount < order.total_price:
        raise HTTPException(
            status_code=400,
            detail="Jumlah pembayaran kurang dari total pesanan"
        )

    for key, value in update_data.items():
        setattr(payment, key, value)

    payment.payment_status = "lunas"

    db.commit()
    db.refresh(payment)

    return payment


# DELETE PAYMENT
@app.delete("/api/payments/{payment_id}")
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db)
):
    payment = db.get(Payment, payment_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Pembayaran tidak ditemukan"
        )

    db.delete(payment)
    db.commit()

    return {
        "message": "Pembayaran berhasil dihapus"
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
