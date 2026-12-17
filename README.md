# FARMORA
**Secure Containerized Livestock Management System**

Aplikasi web peternakan sederhana menggunakan Python Flask dan SQLite. Fitur yang tersedia:
- Login dan logout dengan password hashing.
- Role-based access control: `admin` dan `user`.
- Dashboard ringkasan.
- CRUD data ternak, pakan, dan catatan kesehatan (khusus admin).
- User biasa hanya dapat melihat data.
- Dockerfile menjalankan aplikasi sebagai non-root user.

## 1. Persiapan lokal
Gunakan Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`. Isi `SECRET_KEY` dengan nilai acak yang panjang dan ganti password admin. Atur environment variable dari terminal atau gunakan extension dotenv; Flask tidak otomatis membaca `.env` tanpa python-dotenv. Cara paling mudah di Windows PowerShell:

```powershell
$env:SECRET_KEY="isi-secret-acak-panjang"
$env:DATABASE_PATH="instance/farmora.db"
$env:ADMIN_USERNAME="admin"
$env:ADMIN_PASSWORD="password-kuat-minimal-12"
```

Buat database dan admin pertama:

```bash
flask --app app init-db
flask --app app create-admin
flask --app app run --debug
```

Buka http://127.0.0.1:5000

## 2. Membuat akun user biasa
Belum ada form pendaftaran publik. Ini disengaja agar pengunjung tidak dapat membuat akun sendiri. Buat akun user melalui SQLite dengan skrip Python lokal yang memakai `werkzeug.security.generate_password_hash`, atau kembangkan fitur manajemen pengguna admin sebelum demo. Jangan menyimpan password teks biasa.

## 3. Docker
Pastikan Docker Desktop aktif. Buat secret dan jalankan:

```bash
docker build -t farmora .
docker volume create farmora-data
docker run -d --name farmora-app \
  -p 5000:5000 \
  -e SECRET_KEY="isi-secret-acak-panjang" \
  -e DATABASE_PATH="/app/instance/farmora.db" \
  -v farmora-data:/app/instance \
  farmora
```

Inisialisasi database dan admin di dalam container:

```bash
docker exec farmora-app flask --app app init-db
docker exec -e ADMIN_USERNAME=admin -e ADMIN_PASSWORD="password-kuat-minimal-12" farmora-app flask --app app create-admin
```

Buka http://localhost:5000

Catatan: untuk tugas praktikum, perintah `docker exec -e ...` di atas digunakan hanya saat membuat admin awal. Jangan menaruh secret asli di Dockerfile, source code, atau repository.

## 4. Catatan keamanan dan batasan
- `SECRET_KEY` wajib diberikan melalui environment.
- Password disimpan dalam bentuk hash.
- Route perubahan data dilindungi role admin.
- Container memakai user non-root.
- `.env` dan database lokal dikecualikan dari Docker build context.
- Untuk penggunaan nyata, tambahkan CSRF protection (misalnya Flask-WTF), rate limiting login, validasi input lebih ketat, backup database, HTTPS, dan pengelolaan secret yang sesuai.
- Aplikasi ini merupakan starter project tugas kuliah, bukan sistem production.

## 5. Pengujian manual
1. Login dengan akun admin yang dibuat.
2. Tambahkan, ubah, dan hapus data ternak.
3. Tambahkan data pakan.
4. Tambahkan catatan kesehatan setelah memiliki data ternak.
5. Buat akun role `user`, login, lalu pastikan akses `/ternak/tambah`, `/pakan/tambah`, `/kesehatan/tambah`, dan `/admin/users` ditolak (403).
6. Coba password salah dan pastikan login ditolak.

Lihat `docs/` untuk template dokumentasi pengujian.

## Membuat akun peternak

1. Login menggunakan akun Admin.
2. Buka menu **Pengguna**.
3. Klik **Tambah Peternak**.
4. Isi username dan password (minimal 8 karakter), lalu simpan.
5. Berikan kredensial tersebut kepada peternak agar dapat login.

Akun yang dibuat melalui halaman ini otomatis memiliki role `user` (Peternak).
