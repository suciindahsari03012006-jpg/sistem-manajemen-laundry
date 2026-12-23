# Use Case Diagram
## Sistem Manajemen Laundry Berbasis Web Terintegrasi

### Aktor
1. Admin
2. Petugas Laundry
3. Kasir

### Use Case Admin
- Melihat dashboard.
- Mengelola data pelanggan.
- Mengelola layanan laundry.
- Mengelola pesanan.
- Melihat laporan.
- Melihat riwayat aktivitas sistem.

### Use Case Petugas Laundry
- Melihat daftar pesanan.
- Melihat antrean laundry.
- Memperbarui status pengerjaan pesanan:
  - Diterima.
  - Dicuci.
  - Dikeringkan.
  - Disetrika.
  - Selesai.
  - Diambil.

### Use Case Kasir
- Melihat data pesanan.
- Melihat detail pembayaran.
- Mencatat pembayaran.
- Memperbarui data pembayaran.

### Use Case Sistem
- Mencatat audit log aktivitas.
- Menghitung ringkasan dashboard.
- Mengirim pembaruan real-time.
- Mengirim pembaruan monitoring secara berkala.
- Melakukan evaluasi simulasi kelengkapan data pesanan menggunakan Mock AI Evaluator.
- Menjalankan mekanisme retry dan fallback jika layanan utama mengalami kegagalan.
- Menampilkan halaman CSR dan SSR.

### Keterangan
Sistem digunakan untuk membantu pengelolaan operasional laundry mulai dari pencatatan pelanggan, layanan, pesanan, proses pengerjaan, hingga pembayaran. Setiap aktivitas penting dicatat melalui audit log dan informasi tertentu dapat diperbarui secara real-time.