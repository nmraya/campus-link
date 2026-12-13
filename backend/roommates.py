from flask import Blueprint, jsonify, request, session, current_app
from sqlalchemy import or_
from database import db, User, RoommateListing

roommates = Blueprint("roommates", __name__)
LISTING_TYPES = ("Offering housing", "Seeking housing")

def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None

def listing_to_dict(listing, user):
    return{
        "id": listing.id,
        "user_id": listing.user_id,
        "username": listing.owner.username,
        "title": listing.title,
        "description": listing.description,
        "location": listing.location,
        "rent": listing.rent,
        "listing_type": listing.listing_type,
        "is_owner": listing.user_id == user.id
    }

def validate_listing(data):
    if not isinstance(data, dict):
        return None, "Invalid request data"
    values = {}
    for field, limit in (("title", 100), ("description", 2000), ("location", 120)):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
            return None, f"{field.capitalize()} must contain 1 to {limit} characters"
        values[field] = value.strip()
    
    rent = data.get("rent")
    if type(rent) is not int or not 0 <= rent <= 100000:
        return None, "Monthly rent must be a whole number from 0 to 100000"
    values["rent"] = rent

    listing_type = data.get("listing_type")
    if listing_type not in LISTING_TYPES:
        return None, "Choose a valid listing type"
    values["listing_type"] = listing_type
    return values, None
@roommates.route("/roommates")
def roommates_page():
    return current_app.send_static_file("roommates.html")

@roommates.route("/api/roommates", methods=["GET"])
def get_roommates():
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    query = RoommateListing.query
    search = request.args.get("search", "").strip()
    listing_type = request.args.get("listing_type", "")
    max_rent = request.args.get("max_rent", "")

    if search:
        query = query.filter(or_(
            RoommateListing.title.icontains(search, autoescape=True),
            RoommateListing.description.icontains(search, autoescape=True),
            RoommateListing.location.icontains(search, autoescape=True)
        ))
    if listing_type:
        if listing_type not in LISTING_TYPES:
            return jsonify({"error": "Invalid listing type"}), 400
        query = query.filter_by(listing_type=listing_type)
    if max_rent:
        try:
            budget = int(max_rent)
        except ValueError:
            return jsonify({"error": "Invalid maximum rent"}), 400
        if not 0 <= budget <= 100000:
            return jsonify({"error": "Invalid maximum rent"}), 400
        query = query.filter(RoommateListing.rent <= budget)
    listings = query.order_by(RoommateListing.id.desc()).all()
    return jsonify([listing_to_dict(item, user) for item in listings])

@roommates.route("/api/roommates", methods=["POST"])
def create_roommate():
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    values, error = validate_listing(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    listing = RoommateListing(user_id=user.id, **values)
    db.session.add(listing)
    db.session.commit()
    return jsonify(listing_to_dict(listing, user)), 201

@roommates.route("/api/roommates/<int:listing_id>", methods=["PUT", "DELETE"])
def change_roommate(listing_id):
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    listing = db.session.get(RoommateListing, listing_id)
    if listing is None:
        return jsonify({"error": "Listing not found"}), 404
    if listing.user_id != user.id:
        return jsonify({"error": "You can only manage your own listings"}), 403

    if request.method == "DELETE":
        db.session.delete(listing)
        db.session.commit()
        return jsonify({"message": "Listing deleted"})
    values, error = validate_listing(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    for field, value in values.items():
        setattr(listing, field, value)
    db.session.commit()
    return jsonify(listing_to_dict(listing, user))