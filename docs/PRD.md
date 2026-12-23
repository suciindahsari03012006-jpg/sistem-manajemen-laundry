# Project Requirement Document

## Nama
Sistem Manajemen Laundry Berbasis Web Terintegrasi

## Latar Belakang
Pencatatan pelanggan, pesanan, status pengerjaan, dan pembayaran laundry secara manual berisiko menimbulkan kesalahan serta menyulitkan pencarian riwayat transaksi.

## Permasalahan
1. Data pelanggan dan pesanan tersebar.
2. Status proses laundry sulit dipantau.
3. Rekap pembayaran membutuhkan pencatatan berulang.
4. Riwayat aktivitas perlu ditelusuri.

## Tujuan
Menyediakan aplikasi terintegrasi untuk mengelola pelanggan, layanan, pesanan, pembayaran, laporan, dan aktivitas operasional.

## Target Pengguna
- Admin/operator laundry
- Petugas laundry
- Kasir

## Functional Requirements
- Login dasar dan pembatasan peran dapat dikembangkan.
- CRUD pelanggan dan layanan.
- Membuat dan melihat pesanan.
- Memperbarui status: diterima, dicuci, dikeringkan, disetrika, selesai, diambil.
- Mencatat pembayaran.
- Dashboard dan laporan.
- Audit log.
- Evaluasi simulasi kelengkapan pesanan.
- Retry/fallback untuk layanan evaluasi.
- Monitoring real-time jumlah klien dan push status berkala.
- Halaman CSR dan SSR.

## Non-Functional Requirements
Validasi backend, password hashing bila autentikasi diaktifkan, konfigurasi rahasia melalui environment, ORM, penanganan error, dan pengujian otomatis.

## Ruang Lingkup
Operasional satu usaha laundry. Pembayaran dicatat sebagai transaksi; integrasi payment gateway tidak termasuk.

## Batasan
AI merupakan mock evaluator. Deployment, migrasi produksi, dan hasil Lighthouse harus dilakukan serta dibuktikan pada lingkungan pengguna.
