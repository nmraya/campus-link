from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from database import db, User

auth = Blueprint("auth", __name__)

# Find accounts by username, ignoring capitalization
def find_users(username):
    return User.query.filter(
        db.func.lower(User.username) == db.func.lower(username)
    ).all()

# Registration
@auth.route("/api/register", methods = ["POST"])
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

    if find_users(username):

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
@auth.route("/api/login", methods=["POST"])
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

    matches = find_users(username)

    # Older accounts may differ only by capitalization, so prefer an exact match
    user = next((u for u in matches if u.username == username), None)
    if not user and len(matches) == 1:
        user = matches[0]

    if not user or not check_password_hash(user.password_hash, password):

        return jsonify({"error": "Invalid username or password"}), 401

    session.clear()

    session["user_id"] = user.id

    return jsonify({"message": "Login successful"}), 200

# Change password for the logged in user
@auth.route("/api/me/password", methods=["PATCH"])
def change_password():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None
    if not user:
        return jsonify({"error": "User not logged in"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    current = data.get("current_password")
    new = data.get("new_password")

    if (not isinstance(current, str) or len(current) > 128
            or not check_password_hash(user.password_hash, current)):
        return jsonify({"error": "Current password is incorrect"}), 400

    if not isinstance(new, str) or not new.strip():
        return jsonify({"error": "Invalid new password"}), 400

    if len(new) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if len(new) > 128:
        return jsonify({"error": "Password is too long"}), 400

    user.password_hash = generate_password_hash(new)
    db.session.commit()

    return jsonify({"message": "Password changed successfully"}), 200

# Logout
@auth.route("/api/logout", methods = ["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

# Retrieve authenticated user profile
@auth.route("/api/me", methods=["GET"])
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
@auth.route("/api/me", methods=["PATCH"])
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

        # Only check when the name really changes, not just its capitalization
        if username.lower() != user.username.lower() and find_users(username):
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