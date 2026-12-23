# Git Workflow
## Sistem Manajemen Laundry Berbasis Web Terintegrasi

### 1. Inisialisasi Repository
```bash
git init
git add .
git commit -m "chore: initial project structure"
```

### 2. Membuat Branch Audit Log
```bash
git branch feat/audit-log
git checkout feat/audit-log
```

Lakukan pengembangan fitur Audit Log, kemudian simpan perubahan:

```bash
git add .
git commit -m "feat: implement audit log"
```

### 3. Merge ke Branch Main
```bash
git checkout main
git merge --no-ff feat/audit-log
```

### 4. Membuat Tag Versi
```bash
git tag v1.0.0
```

### 5. Branch Fitur Lain
Branch fitur dapat dibuat sesuai perkembangan aplikasi, antara lain:
- `feat/database`
- `feat/api`
- `feat/websocket`
- `feat/ai-evaluator`
- `feat/authentication`

### 6. Bukti yang Harus Dikumpulkan
- Screenshot commit awal.
- Screenshot branch fitur.
- Screenshot commit fitur Audit Log.
- Screenshot hasil merge.
- Screenshot tag `v1.0.0`.
- Screenshot file `.gitignore`.
- Screenshot file `.env.example`.

### 7. Perintah Pemeriksaan Git
```bash
git branch
git log --oneline --graph --all
git tag
git status
```

Perintah tersebut digunakan untuk memeriksa branch, riwayat commit, tag, dan kondisi repository.

### Implementasi Audit Log

Fitur Audit Log digunakan untuk mencatat aktivitas sistem, seperti alamat IP, endpoint, dan status respons. Implementasi menggunakan interface `ILogTracker` dan class `MemoryLogTracker` untuk mengelola pencatatan serta menghitung frekuensi status.