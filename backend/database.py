from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)

class RoommateListing(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(2000), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    rent = db.Column(db.Integer, nullable=False)
    listing_type = db.Column(db.String(30), nullable=False)

    # Roommate compatibility preferences
    interests = db.Column(db.String(500), nullable=False, default="")
    sleep_schedule = db.Column(db.String(30), nullable=False, default="")
    cleanliness = db.Column(db.String(30), nullable=False, default="")
    noise_preference = db.Column(db.String(30), nullable=False, default="")
    guest_preference = db.Column(db.String(30), nullable=False, default="")
    move_in_date = db.Column(db.String(20), nullable=False, default="")
    housing_arrangement = db.Column(
    db.String(40),
    nullable=False,
    default="Not specified",
    server_default="Not specified"
    )

    owner = db.relationship("User")

class Club(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(40), nullable=False)
    description = db.Column(db.String(2000), nullable=False)
    meeting = db.Column(db.String(200), nullable=False)
    contact = db.Column(db.String(150), nullable=False)
    owner = db.relationship("User")

study_group_members = db.Table(
    "study_group_members",
    db.Column("group_id", db.Integer, db.ForeignKey("study_group.id"), primary_key=True),
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True)
)

class StudyGroup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(2000), nullable=False)
    meeting_time = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    owner = db.relationship("User")
    members = db.relationship("User", secondary=study_group_members)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    sender_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )

    receiver_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )

    content = db.Column(db.Text, nullable=False)

    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    is_read = db.Column(db.Boolean, default=False, nullable=False)