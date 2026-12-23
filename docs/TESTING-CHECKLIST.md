# Checklist Bukti Pengujian
## Sistem Manajemen Laundry Berbasis Web Terintegrasi

Keterangan:
- [x] Pengujian sudah dilakukan.
- [~] Pengujian sebagian sudah dilakukan atau masih perlu bukti tambahan.
- [ ] Belum dipastikan selesai.

### 1. Database dan CRUD
- [~] CRUD pelanggan: create, read, update, dan delete (penghapusan pelanggan dengan pesanan terkait sudah diuji dan menghasilkan HTTP 409).
- [x] CRUD layanan.
- [x] CRUD pesanan.
- [x] Pengujian pembayaran: tambah, baca, ubah, dan hapus.
- [x] Foreign key dan data tidak ditemukan.
- [x] Validasi input valid dan invalid (HTTP 422).

### 2. Audit Log dan SOLID
- [~] Audit log: pencatatan aktivitas dan pemeriksaan log sudah dilakukan; pengujian status 200, 404, 500, serta IP unik perlu dipastikan.
- [x] SOLID: penerapan interface, implementasi, dependency injection, dan pengujian melalui kode serta tes.

### 3. AI Evaluator
- [x] Pengujian output valid.
- [x] Pengujian output tidak valid.
- [x] Pengujian validasi skema Pydantic.
- [x] Pengujian penggantian implementasi evaluator.

### 4. Retry dan Fallback
- [x] Sukses pada percobaan awal.
- [x] Gagal sementara kemudian berhasil.
- [x] Retry habis.
- [x] Fallback aktif.
- [x] Pencatatan log JSON terstruktur.

### 5. WebSocket
- [x] Pengujian menggunakan dua klien.
- [x] Pembaruan jumlah pengguna saat klien terhubung.
- [x] Pembaruan jumlah pengguna saat klien terputus.
- [x] Server push setiap 5 detik.

### 6. CSR dan SSR
- [x] Halaman CSR berhasil menampilkan data.
- [x] Halaman SSR berhasil menampilkan data.
- [x] Data CSR dan SSR diperiksa.
- [x] Pengujian Lighthouse menggunakan Fast 3G.

### 7. Hasil Lighthouse
- CSR: Performance 100, FCP 0,8 detik, LCP 1,1 detik.
- SSR: Performance 100, FCP 0,8 detik, LCP 0,8 detik.

### 8. Git dan Dokumentasi
- [ ] GitHub Actions: lint, test, dan build perlu diperiksa.
- [ ] Screenshot demonstrasi dan dokumentasi perlu dikumpulkan serta diperiksa.

### 9. Pengujian Otomatis
- [x] Pytest: 13 pengujian berhasil.
- [x] Tidak ada pengujian yang gagal pada hasil terakhir.

### Kesimpulan
Sebagian besar fitur utama sistem telah diuji. Beberapa bukti tambahan masih perlu diperiksa, terutama pengujian audit log secara lengkap, GitHub Actions, dan pengumpulan screenshot demonstrasi.