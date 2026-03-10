from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)
from datetime import datetime

app = Flask(__name__)
CORS(app)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ticket.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# ======================
# MODELS
# ======================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    date = db.Column(db.String(100), nullable=False)
    total_seats = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'))
    seats_booked = db.Column(db.Integer, nullable=False)
    booking_time = db.Column(db.DateTime, default=datetime.utcnow)

# ======================
# INIT DB
# ======================

with app.app_context():
    db.create_all()

# ======================
# AUTH ROUTES
# ======================

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()



    existing_user = User.query.filter_by(username=data['username']).first()

    if existing_user:
        return jsonify({"message": "Username already registered"}), 400




    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(username=data['username'], password=hashed_pw)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()

    if user and bcrypt.check_password_hash(user.password, data['password']):
        token = create_access_token(identity=str(user.id))
        return jsonify(access_token=token)

    return jsonify({"message": "Invalid credentials"}), 401



@app.route('/events', methods=['GET'])
def get_events():
    events = Event.query.all()
    result = []

    for event in events:
        result.append({
            "id": event.id,
            "title": event.title,
            "date": event.date,
            "available_seats": event.available_seats
        })

    return jsonify(result)


@app.route('/events', methods=['POST'])
@jwt_required()
def create_event():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user.is_admin:
        return jsonify({"message": "Admin access required"}), 403

    data = request.get_json()

    event = Event(
        title=data['title'],
        date=data['date'],
        total_seats=data['total_seats'],
        available_seats=data['total_seats']
    )

    db.session.add(event)
    db.session.commit()

    return jsonify({"message": "Event created successfully"}), 201




@app.route('/book/<int:event_id>', methods=['POST'])
@jwt_required()
def book_ticket(event_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    seats = data['seats']

    event = Event.query.get(event_id)

    if not event:
        return jsonify({"message": "Event not found"}), 404

    if event.available_seats < seats:
        return jsonify({"message": "Not enough seats available"}), 400

    event.available_seats -= seats

    booking = Booking(
        user_id=user_id,
        event_id=event.id,
        seats_booked=seats
    )

    db.session.add(booking)
    db.session.commit()

    return jsonify({"message": "Booking successful"})


@app.route('/my-bookings', methods=['GET'])
@jwt_required()
def my_bookings():
    user_id = get_jwt_identity()
    bookings = Booking.query.filter_by(user_id=user_id).all()

    result = []
    for booking in bookings:
        event = Event.query.get(booking.event_id)
        result.append({
            "booking_id": booking.id,
            "event_title": event.title,
            "event_date": event.date,
            "total_seats_booked": booking.seats_booked,
            "booking_time": booking.booking_time.strftime("%Y-%m-%d %H:%M:%S")

        })

    return jsonify(result)


from flask import send_from_directory

@app.route("/")
def register_page():
    return send_from_directory(".", "register.html")

@app.route("/login-page")
def login_page():
    return send_from_directory(".", "login.html")

@app.route("/dashboard-page")
def dashboard_page():
    return send_from_directory(".", "dashboard.html")

if __name__ == '__main__':
    app.run(debug=True)