from app import Reservation, db
from datetime import date


def test_pago_simulado(client):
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

    # crear reserva directa en la BD para simplificar
    with client.application.app_context():
        reserva = Reservation(
            user_id=1,
            room_id=1,
            checkin=date(2025, 11, 10),   # ✅ ahora son objetos date
            checkout=date(2025, 11, 12),
            total=200000,
            estado="PENDIENTE"
        )
        db.session.add(reserva)
        db.session.commit()
        reserva_id = reserva.id

    # pago simulado
    resp = client.post(f"/pago/{reserva_id}", follow_redirects=True)
    assert resp.status_code == 200
