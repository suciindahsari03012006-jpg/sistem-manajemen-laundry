# API Documentation

## Sistem Manajemen Laundry Berbasis Web Terintegrasi

Dokumentasi API menggunakan FastAPI. Dokumentasi interaktif tersedia melalui `/docs`.

### 1. Health Check
- GET `/health`

### 2. Customer API
- GET `/api/customers` – Menampilkan seluruh pelanggan.
- POST `/api/customers` – Menambahkan pelanggan.
- GET `/api/customers/{customer_id}` – Melihat detail pelanggan.
- PUT `/api/customers/{customer_id}` – Memperbarui pelanggan.
- DELETE `/api/customers/{customer_id}` – Menghapus pelanggan.

### 3. Laundry Service API
- GET `/api/services` – Menampilkan seluruh layanan.
- POST `/api/services` – Menambahkan layanan.
- GET `/api/services/{service_id}` – Melihat detail layanan.
- PUT `/api/services/{service_id}` – Memperbarui layanan.
- DELETE `/api/services/{service_id}` – Menghapus layanan.

### 4. Order API
- GET `/api/orders` – Menampilkan seluruh pesanan.
- POST `/api/orders` – Membuat pesanan.
- GET `/api/orders/{order_id}` – Melihat detail pesanan.
- PUT `/api/orders/{order_id}` – Memperbarui pesanan.
- PUT `/api/orders/{order_id}/status` – Memperbarui status pesanan.
- PATCH `/api/orders/{order_id}/status` – Memperbarui sebagian data status pesanan.
- DELETE `/api/orders/{order_id}` – Menghapus pesanan.

Status pesanan:
- diterima
- dicuci
- dikeringkan
- disetrika
- selesai
- diambil

### 5. Payment API
- POST `/api/orders/{order_id}/payments` – Mencatat pembayaran.
- GET `/api/payments` – Menampilkan seluruh pembayaran.
- GET `/api/payments/{payment_id}` – Melihat detail pembayaran.
- PUT `/api/payments/{payment_id}` – Memperbarui pembayaran.
- DELETE `/api/payments/{payment_id}` – Menghapus pembayaran.

### 6. Dashboard dan Audit Log
- GET `/api/dashboard` – Menampilkan ringkasan dashboard.
- GET `/api/audit` – Menampilkan ringkasan dan riwayat aktivitas.

### 7. AI Evaluator
- POST `/api/ai/evaluate` – Melakukan evaluasi simulasi kelengkapan data pesanan menggunakan MockAIEvaluator.

### 8. Layered Architecture API
- GET `/api/layered/customers` – Menampilkan pelanggan melalui layered architecture.
- GET `/api/layered/customers/{customer_id}` – Melihat detail pelanggan.
- POST `/api/layered/orders` – Membuat pesanan melalui layered architecture.

### 9. CSR dan SSR
- GET `/csr` – Menampilkan halaman Client Side Rendering.
- GET `/ssr` – Menampilkan halaman Server Side Rendering.

### 10. Dokumentasi Interaktif
- GET `/docs` – Membuka dokumentasi interaktif Swagger UI.

### 11. Validasi dan HTTP Status Code
API menggunakan Pydantic untuk validasi input dan FastAPI untuk penanganan respons.

Status code yang digunakan dan telah diuji:
- 200 – Berhasil.
- 201 – Data berhasil dibuat.
- 400 – Permintaan tidak dapat diproses.
- 404 – Data tidak ditemukan.
- 409 – Terjadi konflik data.
- 422 – Validasi input gagal.