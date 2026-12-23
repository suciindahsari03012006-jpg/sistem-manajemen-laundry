# Risiko Keamanan dan Mitigasi
## Sistem Manajemen Laundry Berbasis Web Terintegrasi

### 1. SQL Injection
**Risiko:** Penyerang dapat mencoba memasukkan perintah SQL melalui input aplikasi.

**Mitigasi:** Menggunakan SQLAlchemy ORM dan parameter binding. Tidak menyusun query SQL secara langsung dari input mentah pengguna.

### 2. Kebocoran Informasi Rahasia
**Risiko:** URL database, token, atau kredensial dapat diketahui pihak lain.

**Mitigasi:** Menyimpan konfigurasi rahasia di file `.env` dan hanya menyediakan `.env.example` sebagai contoh konfigurasi. File `.env` tidak boleh dimasukkan ke Git.

### 3. Akses Tidak Sah
**Risiko:** Pihak yang tidak berwenang dapat mengakses atau mengubah data laundry.

**Mitigasi:** Sebelum digunakan di lingkungan produksi, aplikasi perlu dilengkapi autentikasi, hashing password menggunakan Argon2 atau bcrypt, dan otorisasi berdasarkan peran pengguna.

### 4. Kebocoran Data melalui Log
**Risiko:** Informasi sensitif dapat tersimpan di dalam log aplikasi.

**Mitigasi:** Tidak mencatat password, token, atau kredensial database. Isi audit log dibatasi pada informasi aktivitas yang diperlukan.

### 5. Konfigurasi CORS Terlalu Luas
**Risiko:** Aplikasi dapat menerima permintaan dari origin yang tidak diinginkan.

**Mitigasi:** Mengatur `CORS_ORIGINS` sesuai domain aplikasi yang diizinkan.

### Kesimpulan
Keamanan aplikasi dilakukan melalui penggunaan ORM, pengelolaan konfigurasi rahasia, pembatasan informasi pada log, dan pengaturan CORS. Autentikasi serta otorisasi berbasis peran perlu dilengkapi sebelum aplikasi digunakan dalam lingkungan produksi.