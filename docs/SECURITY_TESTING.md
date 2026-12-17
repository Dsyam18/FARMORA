# Checklist Security Testing FARMORA

Catat hasil, tanggal, screenshot, dan status (Pass/Fail) untuk setiap pengujian.

1. Login valid: username dan password benar -> masuk dashboard.
2. Login tidak valid: password salah -> login ditolak.
3. Authorization: role `user` membuka `/admin/users` -> HTTP 403.
4. Least privilege: role `user` membuka `/ternak/tambah` -> HTTP 403.
5. Secret management: pastikan `SECRET_KEY` tidak ditulis di source code dan `.env` tidak masuk repository/image.
6. Container: periksa proses aplikasi berjalan sebagai user non-root.
7. CRUD: admin dapat menambah, melihat, mengubah, dan menghapus data ternak/pakan/kesehatan.

Catatan: jangan mengklaim pengujian berhasil sebelum benar-benar menjalankannya dan menyimpan bukti.
