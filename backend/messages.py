from flask import Blueprint, jsonify, request, session
from sqlalchemy import or_, and_
from database import db, User, Message

messages = Blueprint("messages", __name__)


# Retrieve users available to message
@messages.route("/api/messages/users", methods=["GET"])
def get_users():
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    users = User.query.filter(User.id != user_id).all()

    return jsonify([
        {
            "id": user.id,
            "username": user.username
        }
        for user in users
    ]), 200


# Send a message
@messages.route("/api/messages", methods=["POST"])
def send_message():
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    receiver_id = data.get("receiver_id")
    content = data.get("content")

    if type(receiver_id) is not int:
        return jsonify({"error": "Invalid recipient"}), 400

    if receiver_id == user_id:
        return jsonify({"error": "Cannot message yourself"}), 400

    if not isinstance(content, str) or not content.strip():
        return jsonify({"error": "Message cannot be empty"}), 400

    content = content.strip()

    if len(content) > 2000:
        return jsonify({"error": "Message is too long"}), 400

    receiver = db.session.get(User, receiver_id)

    if not receiver:
        return jsonify({"error": "User not found"}), 404

    message = Message(
        sender_id=user_id,
        receiver_id=receiver_id,
        content=content
    )

    db.session.add(message)
    db.session.commit()

    return jsonify({"message": "Message sent successfully"}), 201


# Retrieve conversation between two users
@messages.route("/api/messages/<int:other_id>", methods=["GET"])
def get_conversation(other_id):
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    other_user = db.session.get(User, other_id)

    if not other_user:
        return jsonify({"error": "User not found"}), 404

    conversation = Message.query.filter(
        or_(
            and_(
                Message.sender_id == user_id,
                Message.receiver_id == other_id
            ),
            and_(
                Message.sender_id == other_id,
                Message.receiver_id == user_id
            )
        )
    ).order_by(Message.timestamp.asc(), Message.id.asc()).all()

    for message in conversation:
        if message.receiver_id == user_id:
            message.is_read = True

    db.session.commit()

    return jsonify([
        {
            "id": message.id,
            "sender_id": message.sender_id,
            "receiver_id": message.receiver_id,
            "content": message.content,
            "timestamp": message.timestamp.isoformat(),
            "is_read": message.is_read
        }
        for message in conversation
    ]), 200


# Retrieve inbox
@messages.route("/api/messages/inbox", methods=["GET"])
def get_inbox():
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    all_messages = Message.query.filter(
        or_(
            Message.sender_id == user_id,
            Message.receiver_id == user_id
        )
    ).order_by(Message.timestamp.desc(), Message.id.desc()).all()

    conversations = {}

    for message in all_messages:
        if message.sender_id == user_id:
            other_id = message.receiver_id
        else:
            other_id = message.sender_id

        if other_id not in conversations:
            other_user = db.session.get(User, other_id)

            if not other_user:
                continue

            conversations[other_id] = {
                "user_id": other_id,
                "username": other_user.username,
                "last_message": message.content,
                "timestamp": message.timestamp.isoformat(),
                "unread_count": 0
            }

        if message.receiver_id == user_id and not message.is_read:
            conversations[other_id]["unread_count"] += 1

    return jsonify(list(conversations.values())), 200