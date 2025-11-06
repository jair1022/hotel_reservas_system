def test_register_and_login(client):
    # registro
    resp = client.post("/register", data={
        "nombre": "Tato",
        "email": "tato@example.com",
        "password": "123456"
    }, follow_redirects=True)
    assert resp.status_code == 200

    # login
    resp = client.post("/login", data={
        "email": "tato@example.com",
        "password": "123456"
    }, follow_redirects=True)
    assert b"Inicio de sesi" in resp.data  # mensaje flash
