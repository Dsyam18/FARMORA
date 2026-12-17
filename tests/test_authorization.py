"""Contoh test authorization; fixture client/admin/user perlu dibuat di conftest.py."""
def test_admin_page_redirects_without_login(client):
    response = client.get("/admin/users")
    assert response.status_code in (302, 401)
