import os
import pytest
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app, db, init_db, BASE_DIR


@pytest.fixture
def client():
    # usar una base de datos separada solo para tests
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "test_hotel.db")

    with app.app_context():
        db.drop_all()
        db.create_all()
        init_db()

    with app.test_client() as client:
        yield client

    # limpiar archivo al final
    test_db_path = os.path.join(BASE_DIR, "test_hotel.db")
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
