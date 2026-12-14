from flask import Flask, jsonify, request, session, redirect
from werkzeug.middleware.proxy_fix import ProxyFix
import os

from database import db
from auth import auth
from roommates import roommates
from clubs import clubs
from study_groups import study_groups
from messages import messages


# Application configuration
app = Flask(__name__)

IS_PRODUCTION = os.getenv("RENDER") == "true"

key = os.getenv("SECRET_KEY")

if not key:
    raise RuntimeError("SECRET_KEY environment variable is not set")

app.secret_key = key


# Handle Render's HTTPS reverse proxy
if IS_PRODUCTION:
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1
    )


# Session cookie settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = IS_PRODUCTION


# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "sqlite:///campuslink.db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# Initialize database
db.init_app(app)


# Register blueprints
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
            return jsonify({
                "error": "Unauthorized origin"
            }), 403

        if request.path != "/api/logout" and not request.is_json:
            return jsonify({
                "error": "JSON required"
            }), 415


# Welcome endpoint
@app.route("/")
def home():
    if session.get("user_id"):
        return redirect("/dashboard.html")

    return app.send_static_file("index.html")


# Health check endpoint
@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


# Serve HTML pages
@app.route("/<page>.html")
def serve_page(page):
    return app.send_static_file(page + ".html")


# Create database tables when the application starts
with app.app_context():
    db.create_all()


# Local development server
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=not IS_PRODUCTION
    )