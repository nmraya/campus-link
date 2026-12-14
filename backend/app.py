from flask import Flask, jsonify, request
import os
from database import db
from auth import auth
from roommates import roommates
from clubs import clubs
from study_groups import study_groups
from messages import messages
from flask import Flask, jsonify, request, session, redirect


# Application configuration
app = Flask(__name__)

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

db.init_app(app)
app.register_blueprint(auth)
app.register_blueprint(roommates)
app.register_blueprint(clubs)
app.register_blueprint(study_groups)
app.register_blueprint(messages)


# Basic CSRF mitigation
@app.before_request
def protect_against_csrf():
    if request.method in ["POST", "PATCH", "PUT", "DELETE"]:
        origin = request.headers.get("Origin")

        if origin and origin != request.host_url.rstrip("/"):
            return jsonify({"error": "Unauthorized origin"}), 403

        if request.path != "/api/logout" and not request.is_json:
            return jsonify({"error": "JSON required"}), 415

# Health / welcome endpoint
@app.route("/")
def home():
    if session.get("user_id"):
        return redirect("/dashboard.html")

    return app.send_static_file("index.html")

# Serve any page in the static folder, e.g. /dashboard.html
@app.route("/<page>.html")
def serve_page(page):
    return app.send_static_file(page + ".html")

# Local development server
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
