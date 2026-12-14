from flask import Blueprint, jsonify, request, session
from sqlalchemy import func
from database import db, User, StudyGroup

study_groups = Blueprint("study_groups", __name__)

LIMITS = {"course": 20, "title": 100, "description": 2000,
          "meeting_time": 100, "location": 120}


def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None


def group_to_dict(group, user):
    return {
        "id": group.id,
        "user_id": group.user_id,
        **{field: getattr(group, field) for field in LIMITS},
        "username": group.owner.username,
        "members": [member.username for member in group.members],
        "is_owner": group.user_id == user.id,
        "is_member": user in group.members
    }


def validate_group(data):
    if not isinstance(data, dict):
        return None, "Invalid request data"
    values = {}
    for field, limit in LIMITS.items():
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
            name = field.replace("_", " ").capitalize()
            return None, f"{name} must contain 1 to {limit} characters"
        values[field] = value.strip()
    values["course"] = " ".join(values["course"].upper().split())
    return values, None


@study_groups.route("/api/study-groups", methods=["GET"])
def get_groups():
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    query = StudyGroup.query
    # Ignore spaces and case, so "cse108" finds "CSE 108"
    course = "".join(request.args.get("course", "").upper().split())
    if course:
        query = query.filter(
            func.replace(StudyGroup.course, " ", "").contains(course, autoescape=True))
    groups = query.order_by(StudyGroup.id.desc()).all()
    return jsonify([group_to_dict(group, user) for group in groups])


@study_groups.route("/api/study-groups", methods=["POST"])
def create_group():
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    values, error = validate_group(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    group = StudyGroup(user_id=user.id, members=[user], **values)
    db.session.add(group)
    db.session.commit()
    return jsonify(group_to_dict(group, user)), 201


@study_groups.route("/api/study-groups/<int:group_id>", methods=["PUT", "DELETE"])
def change_group(group_id):
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    group = db.session.get(StudyGroup, group_id)
    if group is None:
        return jsonify({"error": "Study group not found"}), 404
    if group.user_id != user.id:
        return jsonify({"error": "You can only manage your own groups"}), 403
    if request.method == "DELETE":
        db.session.delete(group)
        db.session.commit()
        return jsonify({"message": "Study group deleted"})
    values, error = validate_group(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    for field, value in values.items():
        setattr(group, field, value)
    db.session.commit()
    return jsonify(group_to_dict(group, user))


@study_groups.route("/api/study-groups/<int:group_id>/membership", methods=["POST", "DELETE"])
def change_membership(group_id):
    user = current_user()
    if user is None:
        return jsonify({"error": "Please log in"}), 401
    group = db.session.get(StudyGroup, group_id)
    if group is None:
        return jsonify({"error": "Study group not found"}), 404
    if request.method == "POST":
        if user not in group.members:
            group.members.append(user)
    elif group.user_id == user.id:
        return jsonify({"error": "Owners cannot leave. Delete the group instead."}), 400
    elif user in group.members:
        group.members.remove(user)
    db.session.commit()
    return jsonify(group_to_dict(group, user))
