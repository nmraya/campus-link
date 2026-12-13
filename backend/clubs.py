from flask import Blueprint, jsonify, request, session, current_app
from sqlalchemy import or_
from database import db, User, Club

clubs = Blueprint("clubs", __name__)
CATEGORIES = ("Academic", "Professional", "Cultural", "Recreational", "Service", "Other")

def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None

def club_to_dict(club, user):
    return {
        "id": club.id,
        "user_id": club.user_id,
        "username": club.owner.username,
        "name": club.name,
        "category": club.category,
        "description": club.description,
        "meeting": club.meeting,
        "contact": club.contact,
        "is_owner": club.user_id == user.id
    }
def validate_club(data):
    if not isinstance(data,dict):
        return None, "Invalid request data"
    values = {}
    for field, limit in(("name", 100), ("description", 2000), ("meeting", 200), ("contact", 150)):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
            return None, f"{field.capitalize()} must contain 1 to {limit} characters"
        values[field] = value.strip()
    category = data.get("category")
    if category not in CATEGORIES:
        return None, "Choose a valid club category"
    values["category"] = category
    return values, None

@clubs.route("/clubs")
def clubs_page():
    return current_app.send_static_file("clubs.html")

@clubs.route("/api/clubs", methods=["GET"])
def get_clubs():
    user = current_user()

    if user is None:
        return jsonify({"error": "Please log in"}), 401

    query = Club.query

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "")

    # Search by club name or description
    if search:
        query = query.filter(or_(
            Club.name.icontains(search, autoescape=True),
            Club.description.icontains(search, autoescape=True)
        ))

    # Filter by category independently
    if category:
        if category not in CATEGORIES:
            return jsonify({"error": "Invalid club category"}), 400

        query = query.filter_by(category=category)

    results = query.order_by(Club.id.desc()).all()

    return jsonify([
        club_to_dict(club, user) for club in results
    ])
@clubs.route("/api/clubs", methods=["POST"])
def create_club():
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    values, error = validate_club(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    club = Club(user_id=user.id, **values)
    db.session.add(club)
    db.session.commit()
    return jsonify(club_to_dict(club, user)), 201
@clubs.route("/api/clubs/<int:club_id>", methods=["PUT", "DELETE"])
def change_club(club_id):
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    club = db.session.get(Club, club_id)
    if club is None:
        return jsonify({"error": "Club not found"}), 404
    if club.user_id != user.id:
        return jsonify({"error": "You can only manage your own clubs"}), 403
    if request.method == "DELETE":
        db.session.delete(club)
        db.session.commit()
        return jsonify({"message": "Club deleted"})
    values, error = validate_club(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    for field, value in values.items():
        setattr(club, field, value)
    db.session.commit()
    return jsonify(club_to_dict(club, user))
