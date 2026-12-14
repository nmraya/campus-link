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

@clubs.route("/clubs")
def clubs_page():
    return current_app.send_static_file("clubs.html")

@clubs.route("/api/clubs", methods=["GET"])
def get_clubs():
    user = current_user()

    if user is None:
        return jsonify({"error": "Please log in"}), 401

    query = Club.query.join(User, Club.user_id == User.id).filter(
    User.email == "directory@campuslink.invalid"
    )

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
