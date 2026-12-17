# Template Security Audit Matrix

| No | Asset | Threat | Vulnerability | Risk | Security Control | Status |
|---|---|---|---|---|---|---|
| 1 | Akun pengguna | Credential theft | Password lemah / tidak terlindungi | High | Password hashing, kebijakan password | Belum diuji |
| 2 | Data ternak | Unauthorized access | Pembatasan akses tidak tepat | High | Authentication dan RBAC | Belum diuji |
| 3 | Konfigurasi aplikasi | Secret leakage | Secret hard-code | High | Environment variable | Belum diuji |
| 4 | Container | Privilege escalation | Proses berjalan sebagai root | Medium | Non-root user | Perlu diverifikasi |
| 5 | Data API/route | Unauthorized operation | Authorization lemah | High | Role-based authorization | Belum diuji |
