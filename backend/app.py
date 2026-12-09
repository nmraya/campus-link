from flask_cors import CORS
from flask import Flask, jsonify, request, session
import os
from werkzeug.security import generate_password_hash, check_password_hash

from flask_sqlalchemy import SQLAlchemy

from sqlalchemy.exc import IntegrityError

# Application configuration
app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"], supports_credentials=True)

key = os.getenv("SECRET_KEY")
if not key:
    raise RuntimeError("SECRET_KEY environment variable is not set")

app.secret_key = key

# Session cookie settings (local development)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///campuslink.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Basic CSRF mitigation
@app.before_request
def protect_against_csrf():
    if request.method in ["POST", "PATCH", "PUT", "DELETE"]:
        origin = request.headers.get("Origin")

        if origin and origin not in ["http://localhost:5173"]:
            return jsonify({"error": "Unauthorized origin"}), 403

        if request.path != "/api/logout" and not request.is_json:
            return jsonify({"error": "JSON required"}), 415

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    password_hash = db.Column(db.String(255), nullable=False)
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)

# Health / welcome endpoint
@app.route("/")
def home():
    return jsonify ({"message": "Welcome to CampusLink!"})

# Registration
@app.route("/api/register", methods = ["POST"])
def register():
    data = request.get_json(silent = True)

    if not isinstance(data, dict)or not data:
        return jsonify({"error": "Invalid request data"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(username,str) or not username.strip():
        return jsonify ({"error": "Invalid username"}), 400

    username = username.strip()

    if len(username) > 80:
        return jsonify({"error": "Error username is too long"}), 400

    if not isinstance(email,str) or not email.strip():
        return jsonify({"error": "Invalid email"}), 400

    email = email.strip().lower()

    if len(email) > 120:
        return jsonify({"error": "Email too long"}), 400

    if "@" not in email:
        return jsonify({"error": "Please enter valid email"}), 400

    if not isinstance(password, str) or not password.strip():
        return jsonify({"error": "Invalid password"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if len(password) > 128:
        return jsonify({"error": "Password is too long"}), 400

    if User.query.filter_by(username=username).first():

        return jsonify({"error": "Username already exists"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 409

    # Store only the salted password hash.
    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        email=email,
        password_hash=hashed_password
    )

    try:
        db.session.add(new_user)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Username or email already exists"}), 409

    return jsonify({"message": "User registered successfully"}), 201

# Login
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Not requested data"}), 400

    username = data.get("username")

    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Invalid username"}), 400

    username = username.strip()

    if not isinstance(password, str) or not password.strip():
        return jsonify({"error": "Invalid password"}), 400

    if len(username) > 80 or len(password) > 128:
        return jsonify({"error": "Invalid credentials"}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password_hash, password):

        return jsonify({"error": "Invalid username or password"}), 401

    session.clear()

    session["user_id"] = user.id

    return jsonify({"message": "Login successful"}), 200

# Logout
@app.route("/api/logout", methods = ["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

# Retrieve authenticated user profile
@app.route("/api/me", methods=["GET"])
def retrieve_info():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"message": "User ID does not exist"}), 401

    user = User.query.filter_by(id=user_id).first()

    if not user:
        return jsonify({"message": "User not found"}), 401

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "major": user.major,
        "graduation_year": user.graduation_year
    }), 200

# Update authenticated user profile
@app.route("/api/me", methods=["PATCH"])
def update_info():

    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"message": "User not logged in"}), 401

    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({"message": "User not found"}), 401

    data = request.get_json(silent = True)
    if not isinstance(data, dict)or not data:

        return jsonify({"message": "Invalid request data"}), 400

    if "username" in data:
        username = data.get("username")

        if not isinstance(username, str) or not username.strip():

            return jsonify({"message": "Invalid username"}), 400

        username = username.strip()

        if len(username) > 80:
            return jsonify({"message": "Error username too long" }), 400

        existing_user = User.query.filter_by(username=username).first()

        if existing_user:

            if existing_user.id != user.id:

                return jsonify({"message": "Username already exists"}), 409

        user.username = username

    if "email" in data:
        email = data.get("email")

        if not isinstance(email, str)or not email.strip():

            return jsonify({"message": "Invalid email"}), 400

        email = email.strip().lower()

        if len(email) > 120:
            return jsonify({"message": "Email is too long"}), 400

        if "@" not in email:
            return jsonify({"message": "Please enter a valid email"}), 400

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            if existing_user.id != user.id:
                return jsonify({"message": "Email already exists"}), 409

        user.email = email

    if "major" in data:
        major = data.get("major")

        if not isinstance(major, str) or not major.strip():
            return jsonify({"message": "Invalid major"}), 400

        major = major.strip()

        if len(major) > 52:
            return jsonify({"message": "Error text too long"}), 400

        user.major = major

    if "graduation_year" in data:

        graduation_year = data.get("graduation_year")

        if not isinstance(graduation_year, int):
            return jsonify({"message": "Invalid graduation year"}), 400

        if graduation_year < 2020 or graduation_year > 2040:
            return jsonify({"message": "Invalid graduation year"}), 400

        user.graduation_year = graduation_year

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"message": "Database constraint violation"}), 409

    return jsonify({"message": "Successfully updated user"}), 200

# Local development server
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
