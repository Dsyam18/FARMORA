"""Contoh test login. Jalankan setelah database dan akun uji disiapkan."""
def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200

def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code in (302, 401)
