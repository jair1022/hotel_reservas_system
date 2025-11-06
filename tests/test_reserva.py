def test_flujo_reserva_basico(client):
    # registro y login
    client.post("/register", data={
        "nombre": "Tato",
        "email": "tato@example.com",
        "password": "123456"
    })
    client.post("/login", data={
        "email": "tato@example.com",
        "password": "123456"
    })

    # búsqueda
    resp = client.post("/search", data={
        "checkin": "2025-11-10",
        "checkout": "2025-11-12",
        "tipo_id": "1"
    }, follow_redirects=True)

    assert resp.status_code == 200
