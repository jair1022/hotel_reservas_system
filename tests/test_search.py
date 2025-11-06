def test_busqueda_sin_login_redirige(client):
    resp = client.post("/search", data={
        "checkin": "2025-11-10",
        "checkout": "2025-11-12",
        "tipo_id": "1"
    }, follow_redirects=False)

    # debería redirigir a login (302)
    assert resp.status_code == 302
