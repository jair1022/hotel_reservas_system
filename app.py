import os
import uuid
from datetime import datetime, date

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SECRET_KEY"] = "super-secreto-hotel"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "hotel_reservas.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ===========================
# MODELOS
# ===========================
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    reservas = db.relationship("Reservation", backref="usuario", lazy=True)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class RoomType(db.Model):
    __tablename__ = "room_types"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)  # simple, doble, suite
    descripcion = db.Column(db.String(255))
    precio_noche = db.Column(db.Float, nullable=False)
    rooms = db.relationship("Room", backref="tipo", lazy=True)


class Room(db.Model):
    __tablename__ = "rooms"
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(10), nullable=False, unique=True)
    room_type_id = db.Column(db.Integer, db.ForeignKey("room_types.id"), nullable=False)
    reservas = db.relationship("Reservation", backref="habitacion", lazy=True)


class Reservation(db.Model):
    __tablename__ = "reservations"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    checkin = db.Column(db.Date, nullable=False)
    checkout = db.Column(db.Date, nullable=False)
    total = db.Column(db.Float, nullable=False)
    estado = db.Column(db.String(20), default="PENDIENTE")  # PENDIENTE / CONFIRMADA / CANCELADA
    pago = db.relationship("Payment", backref="reserva", uselist=False)


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey("reservations.id"), nullable=False)
    fecha_pago = db.Column(db.DateTime, default=datetime.utcnow)
    metodo = db.Column(db.String(50), default="tarjeta_simulada")
    transaction_id = db.Column(db.String(100), unique=True)
    monto = db.Column(db.Float, nullable=False)
    estado = db.Column(db.String(20), default="APROBADO")  # APROBADO / RECHAZADO


# ===========================
# FUNCIONES DE INICIO
# ===========================
def init_db():
    """Crea tablas y datos mínimos si no existen."""
    db.create_all()

    if RoomType.query.count() == 0:
        simple = RoomType(nombre="simple", descripcion="Habitación sencilla", precio_noche=100000)
        doble = RoomType(nombre="doble", descripcion="Habitación doble", precio_noche=150000)
        suite = RoomType(nombre="suite", descripcion="Suite ejecutiva", precio_noche=250000)
        db.session.add_all([simple, doble, suite])
        db.session.commit()

        # habitaciones de ejemplo
        rooms = [
            Room(numero="101", room_type_id=simple.id),
            Room(numero="102", room_type_id=simple.id),
            Room(numero="201", room_type_id=doble.id),
            Room(numero="202", room_type_id=doble.id),
            Room(numero="301", room_type_id=suite.id),
        ]
        db.session.add_all(rooms)
        db.session.commit()


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def room_available(room_id: int, checkin: date, checkout: date) -> bool:
    """
    Una habitación está disponible si NO hay reservas que se solapen:
    (checkin_existente < checkout_nueva) y (checkout_existente > checkin_nueva)
    """
    solapes = Reservation.query.filter(
        Reservation.room_id == room_id,
        Reservation.checkin < checkout,
        Reservation.checkout > checkin,
        Reservation.estado != "CANCELADA",
    ).count()
    return solapes == 0


# ===========================
# RUTAS
# ===========================
@app.route("/")
def home():
    user = get_current_user()
    tipos = RoomType.query.all()
    return render_template("index.html", user=user, tipos=tipos)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("El correo ya está registrado", "danger")
            return redirect(url_for("register"))

        user = User(nombre=nombre, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registro exitoso, ahora inicia sesión", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Credenciales incorrectas", "danger")
            return redirect(url_for("login"))

        session["user_id"] = user.id
        flash("Inicio de sesión exitoso", "success")
        return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada", "info")
    return redirect(url_for("home"))


@app.route("/search", methods=["POST"])
def search():
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión para buscar habitaciones", "warning")
        return redirect(url_for("login"))

    tipo_id = request.form.get("tipo_id")
    checkin_str = request.form.get("checkin")
    checkout_str = request.form.get("checkout")

    try:
        checkin = datetime.strptime(checkin_str, "%Y-%m-%d").date()
        checkout = datetime.strptime(checkout_str, "%Y-%m-%d").date()
    except Exception:
        flash("Fechas inválidas", "danger")
        return redirect(url_for("home"))

    if checkout <= checkin:
        flash("La fecha de salida debe ser mayor que la de entrada", "danger")
        return redirect(url_for("home"))

    rooms = Room.query.filter_by(room_type_id=tipo_id).all()
    disponibles = [r for r in rooms if room_available(r.id, checkin, checkout)]

    tipo = RoomType.query.get(tipo_id)
    return render_template(
        "search_results.html",
        user=user,
        tipo=tipo,
        checkin=checkin_str,
        checkout=checkout_str,
        rooms=disponibles,
    )


@app.route("/reservar/<int:room_id>", methods=["GET", "POST"])
def reservar(room_id):
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("login"))

    room = Room.query.get_or_404(room_id)
    checkin_str = request.args.get("checkin")
    checkout_str = request.args.get("checkout")

    checkin = datetime.strptime(checkin_str, "%Y-%m-%d").date()
    checkout = datetime.strptime(checkout_str, "%Y-%m-%d").date()

    if not room_available(room.id, checkin, checkout):
        flash("La habitación ya no está disponible en esas fechas", "danger")
        return redirect(url_for("home"))

    noches = (checkout - checkin).days
    total = noches * room.tipo.precio_noche

    # creación directa de la reserva y paso a pago
    reserva = Reservation(
        user_id=user.id,
        room_id=room.id,
        checkin=checkin,
        checkout=checkout,
        total=total,
        estado="PENDIENTE",
    )
    db.session.add(reserva)
    db.session.commit()

    return redirect(url_for("pago", reserva_id=reserva.id))


@app.route("/pago/<int:reserva_id>", methods=["GET", "POST"])
def pago(reserva_id):
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("login"))

    reserva = Reservation.query.get_or_404(reserva_id)

    if request.method == "POST":
        # simulación de pago
        trans_id = str(uuid.uuid4())
        pago = Payment(
            reservation_id=reserva.id,
            monto=reserva.total,
            transaction_id=trans_id,
            estado="APROBADO",
        )
        reserva.estado = "CONFIRMADA"
        db.session.add(pago)
        db.session.commit()
        flash("Pago simulado exitoso. Reserva confirmada.", "success")
        return redirect(url_for("mis_reservas"))

    return render_template("pago.html", user=user, reserva=reserva)


@app.route("/mis-reservas")
def mis_reservas():
    user = get_current_user()
    if not user:
        flash("Debes iniciar sesión", "warning")
        return redirect(url_for("login"))

    reservas = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.checkin.desc()).all()
    return render_template("reservas.html", user=user, reservas=reservas)


@app.route("/dashboard-simple")
def dashboard_simple():
    """
    Pantalla muy básica para cumplir con 'dashboard visual' de la app.
    El grueso del dashboard lo vas a hacer en sistema_metricas.py.
    """
    total_reservas = Reservation.query.count()
    total_confirmadas = Reservation.query.filter_by(estado="CONFIRMADA").count()
    total_usuarios = User.query.count()
    total_pagadas = Payment.query.count()

    return render_template(
        "dashboard.html",
        total_reservas=total_reservas,
        total_confirmadas=total_confirmadas,
        total_usuarios=total_usuarios,
        total_pagadas=total_pagadas,
    )


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
