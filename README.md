# Sistem Manajemen Laundry

Aplikasi web terintegrasi untuk mengelola pelanggan, layanan, pesanan, proses laundry, pembayaran, laporan, audit log, evaluasi simulasi, retry/fallback, dan monitoring real-time.

## Teknologi
- Backend: Python, FastAPI, Pydantic, SQLAlchemy
- Database wajib proyek: MySQL (dapat diganti PostgreSQL melalui `DATABASE_URL`)
- Frontend: HTML, CSS, JavaScript (CSR dan SSR sederhana)
- Real-time: Node.js + `ws`
- Testing: pytest
- Version control: Git

## Menjalankan secara lokal
1. Install Python 3.11+ dan Node.js.
2. Buat database MySQL bernama `laundry_db`.
3. Salin `.env.example` menjadi `.env`, lalu sesuaikan `DATABASE_URL`.
4. Backend:
   ```bash
   cd backend
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
5. Frontend: buka `frontend/index.html` menggunakan Live Server (port 5500).
6. WebSocket:
   ```bash
   cd websocket-server
   npm install
   npm start
   ```
7. API docs: http://localhost:8000/docs

## Catatan penting
- `Base.metadata.create_all()` dipakai agar contoh dapat dijalankan langsung. Untuk penyerahan final, buat migration Alembic dan simpan bukti migrasi.
- AI evaluator adalah simulasi lokal (Mock), bukan layanan AI eksternal.
- CSR dan SSR tersedia sebagai `/csr` dan `/ssr` pada backend. Lakukan Lighthouse sendiri di Chrome dengan Fast 3G dan catat hasil aktual.
- Ganti secret lokal. Jangan commit `.env`.
- Sebelum dikumpulkan, jalankan seluruh test, uji CRUD, uji dua klien WebSocket, ambil screenshot, dan sesuaikan dokumen dengan hasil nyata.
