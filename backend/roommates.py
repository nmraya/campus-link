from flask import Blueprint, jsonify, request, session, current_app
from sqlalchemy import or_
from database import db, User, RoommateListing
from datetime import date

roommates = Blueprint("roommates", __name__)

LISTING_TYPES = (
    "Seeking a roommate",
    "Seeking housing"
)

HOUSING_ARRANGEMENTS = (
    "Men's shared housing",
    "Women's shared housing",
    "Mixed-gender housing",
    "No preference",
    "Not specified"
)

SLEEP_SCHEDULES = (
    "Early bird",
    "Night owl",
    "Flexible"
)

CLEANLINESS_LEVELS = (
    "Very clean",
    "Moderately clean",
    "Relaxed"
)

NOISE_PREFERENCES = (
    "Quiet",
    "Moderate",
    "Social"
)

GUEST_PREFERENCES = (
    "Rarely",
    "Occasionally",
    "Frequently"
)


def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None


def parse_interests(interests):
    return {
        interest.strip().lower()
        for interest in interests.split(",")
        if interest.strip()
    }


def calculate_compatibility(mine, other):
    if mine is None or mine.user_id == other.user_id:
        return None

    score = 0
    possible = 0

    # Shared interests: 40 points
    my_interests = parse_interests(mine.interests)
    their_interests = parse_interests(other.interests)

    if my_interests and their_interests:
        shared = my_interests & their_interests
        combined = my_interests | their_interests

        score += 40 * len(shared) / len(combined)
        possible += 40

    # Lifestyle preferences: 40 points
    for field in (
        "sleep_schedule",
        "cleanliness",
        "noise_preference",
        "guest_preference"
    ):
        my_value = getattr(mine, field)
        their_value = getattr(other, field)

        if my_value and their_value:
            possible += 10

            if my_value == their_value:
                score += 10

    # Budget compatibility: 10 points
    if mine.rent > 0 and other.rent > 0:
        difference = abs(mine.rent - other.rent)
        possible += 10

        if difference <= 100:
            score += 10
        elif difference <= 200:
            score += 5

    # Preferred location: 10 points
    if mine.location and other.location:
        possible += 10

        if mine.location.strip().lower() == other.location.strip().lower():
            score += 10

    if possible == 0:
        return None

    return round(score / possible * 100)


def listing_to_dict(listing, user, mine=None):
    shared_interests = []

    if mine is not None and listing.user_id != user.id:
        shared_interests = sorted(
            parse_interests(mine.interests)
            & parse_interests(listing.interests)
        )

    return {
        "id": listing.id,
        "user_id": listing.user_id,
        "username": listing.owner.username,
        "major": listing.owner.major,
        "graduation_year": listing.owner.graduation_year,

        "title": listing.title,
        "description": listing.description,
        "location": listing.location,
        "rent": listing.rent,
        "listing_type": listing.listing_type,
        "housing_arrangement": listing.housing_arrangement,

        "interests": listing.interests,
        "sleep_schedule": listing.sleep_schedule,
        "cleanliness": listing.cleanliness,
        "noise_preference": listing.noise_preference,
        "guest_preference": listing.guest_preference,
        "move_in_date": listing.move_in_date,

        "compatibility": calculate_compatibility(mine, listing),
        "shared_interests": shared_interests,
        "is_owner": listing.user_id == user.id
    }


def validate_listing(data):
    if not isinstance(data, dict):
        return None, "Invalid request data"

    values = {}

    for field, limit in (
        ("title", 100),
        ("description", 2000),
        ("interests", 500)
    ):
        value = data.get(field)

        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value.strip()) > limit
        ):
            return None, (
                f"{field.capitalize()} must contain "
                f"1 to {limit} characters"
            )

        values[field] = value.strip()

    if not parse_interests(values["interests"]):
        return None, "Enter at least one interest"

    for field, choices in (
        ("listing_type", LISTING_TYPES),
        ("sleep_schedule", SLEEP_SCHEDULES),
        ("cleanliness", CLEANLINESS_LEVELS),
        ("noise_preference", NOISE_PREFERENCES),
        ("guest_preference", GUEST_PREFERENCES),
        ("housing_arrangement", HOUSING_ARRANGEMENTS)
    ):
        value = data.get(field)

        if value not in choices:
            return None, (
                f"Choose a valid {field.replace('_', ' ')}"
            )

        values[field] = value

    seeking_roommate = (
        values["listing_type"] == "Seeking a roommate"
    )

    location = data.get("location", "")

    if not isinstance(location, str):
        return None, "Invalid location"

    location = location.strip()

    if len(location) > 120:
        return None, "Location is too long"

    if seeking_roommate and not location:
        return None, "Enter your housing location"

    values["location"] = location

    if (
        seeking_roommate
        and values["housing_arrangement"] == "No preference"
    ):
        return None, "Choose your current household arrangement"

    rent = data.get("rent")

    if type(rent) is not int or not 0 <= rent <= 100000:
        return None, "Enter a valid monthly rent or budget"

    values["rent"] = rent

    move_in_date = data.get("move_in_date", "")

    if not isinstance(move_in_date, str):
        return None, "Invalid move-in date"

    if move_in_date:
        try:
            parsed = date.fromisoformat(move_in_date)
            move_in_date = parsed.isoformat()
        except ValueError:
            return None, "Invalid move-in date"

    values["move_in_date"] = move_in_date

    return values, None


@roommates.route("/roommates")
def roommates_page():
    return current_app.send_static_file("roommates.html")


@roommates.route("/api/roommates", methods=["GET"])
def get_roommates():
    user = current_user()

    if user is None:
        return jsonify({"error": "Please log in"}), 401

    # Use the user's latest roommate profile for matching
    mine = RoommateListing.query.filter_by(
        user_id=user.id
    ).order_by(
        RoommateListing.id.desc()
    ).first()

    query = RoommateListing.query

    search = request.args.get("search", "").strip()
    listing_type = request.args.get("listing_type", "")
    max_rent = request.args.get("max_rent", "")

    if search:
        query = query.filter(or_(
            RoommateListing.title.icontains(
                search, autoescape=True
            ),
            RoommateListing.description.icontains(
                search, autoescape=True
            ),
            RoommateListing.location.icontains(
                search, autoescape=True
            ),
            RoommateListing.interests.icontains(
                search, autoescape=True
            ),
            RoommateListing.owner.has(
                User.username.icontains(
                    search, autoescape=True
                )
            ),
            RoommateListing.owner.has(
                User.major.icontains(
                    search, autoescape=True
                )
            )
        ))

    if listing_type:
        if listing_type not in LISTING_TYPES:
            return jsonify({
                "error": "Invalid listing type"
            }), 400

        query = query.filter_by(
            listing_type=listing_type
        )

    if max_rent:
        try:
            budget = int(max_rent)
        except ValueError:
            return jsonify({
                "error": "Invalid maximum rent"
            }), 400

        if not 0 <= budget <= 100000:
            return jsonify({
                "error": "Invalid maximum rent"
            }), 400

        query = query.filter(
            RoommateListing.rent <= budget
        )

    listings = query.order_by(
        RoommateListing.id.desc()
    ).all()

    results = [
        listing_to_dict(item, user, mine)
        for item in listings
    ]

    # Own listings first, then highest compatibility
    results.sort(
        key=lambda item: (
            item["is_owner"],
            item["compatibility"]
            if item["compatibility"] is not None
            else -1
        ),
        reverse=True
    )

    return jsonify(results)


@roommates.route("/api/roommates", methods=["POST"])
def create_roommate():
    user = current_user()

    if user is None:
        return jsonify({"error": "Please log in"}), 401

    values, error = validate_listing(
        request.get_json(silent=True)
    )

    if error:
        return jsonify({"error": error}), 400

    listing = RoommateListing(
        user_id=user.id,
        **values
    )

    db.session.add(listing)
    db.session.commit()

    return jsonify(
        listing_to_dict(listing, user)
    ), 201


@roommates.route(
    "/api/roommates/<int:listing_id>",
    methods=["PUT", "DELETE"]
)
def change_roommate(listing_id):
    user = current_user()

    if user is None:
        return jsonify({"error": "Please log in"}), 401

    listing = db.session.get(
        RoommateListing, listing_id
    )

    if listing is None:
        return jsonify({"error": "Listing not found"}), 404

    if listing.user_id != user.id:
        return jsonify({
            "error": "You can only manage your own listings"
        }), 403

    if request.method == "DELETE":
        db.session.delete(listing)
        db.session.commit()

        return jsonify({
            "message": "Listing deleted"
        })

    values, error = validate_listing(
        request.get_json(silent=True)
    )

    if error:
        return jsonify({"error": error}), 400

    for field, value in values.items():
        setattr(listing, field, value)

    db.session.commit()

    return jsonify(
        listing_to_dict(listing, user)
    )