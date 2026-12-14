from flask import Flask, jsonify, request, session, redirect
from werkzeug.middleware.proxy_fix import ProxyFix
import os
from sqlalchemy import inspect, text    

from database import db, User
from auth import auth
from roommates import roommates
from clubs import clubs
from study_groups import study_groups
from messages import messages


# Application configuration
app = Flask(__name__)

is_production = os.getenv("RENDER") == "true"

key = os.getenv("SECRET_KEY")

if not key:
    raise RuntimeError("SECRET_KEY environment variable is not set")

app.secret_key = key


# Render reverse proxy configuration
if is_production:
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1
    )


# Session cookie settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = is_production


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


# Create database tables
with app.app_context():
    db.create_all()

    columns = {
        column["name"]
        for column in inspect(db.engine).get_columns(
            "roommate_listing"
        )
    }

    with db.engine.begin() as connection:

        if "housing_arrangement" not in columns:
            connection.execute(text("""
                ALTER TABLE roommate_listing
                ADD COLUMN housing_arrangement VARCHAR(40)
                NOT NULL DEFAULT 'Not specified'
            """))

        connection.execute(text("""
            UPDATE roommate_listing
            SET listing_type = 'Seeking a roommate'
            WHERE listing_type = 'Offering housing'
        """))


# Protect authenticated pages and API endpoints
@app.before_request
def protect_pages():

    protected_pages = {
        "dashboard.html",
        "roommates.html",
        "clubs.html",
        "study-groups.html",
        "messages.html",
        "profile.html",
        "dashboard",
        "roommates",
        "clubs",
        "study-groups",
        "messages",
        "profile"
    }

    public_api = {
        "/api/login",
        "/api/register",
        "/api/logout"
    }

    path = request.path.strip("/")

    if path.startswith("static/"):
        path = path.removeprefix("static/")

    protected_page = path in protected_pages

    protected_api = (
        request.path.startswith("/api/")
        and request.path not in public_api
    )

    if protected_page or protected_api:

        user_id = session.get("user_id")

        if not user_id or db.session.get(User, user_id) is None:

            session.clear()

            if protected_api:
                return jsonify({
                    "error": "Please log in to continue."
                }), 401

            return redirect("/login.html")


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


# Prevent caching of HTML pages and API responses
@app.after_request
def prevent_page_caching(response):

    if (
        response.mimetype == "text/html"
        or request.path.startswith("/api/")
    ):

        response.headers["Cache-Control"] = (
            "no-store, no-cache, must-revalidate, max-age=0"
        )

        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response


# Render health check
@app.route("/health")
@app.route("/healthz")
def health_check():
    return jsonify({"status": "healthy"}), 200


# Homepage
@app.route("/")
def home():

    user_id = session.get("user_id")

    if user_id:

        if db.session.get(User, user_id) is not None:
            return redirect("/dashboard.html")

        session.clear()

    return app.send_static_file("index.html")


# Serve HTML pages
@app.route("/<page>.html")
def serve_page(page):
    return app.send_static_file(page + ".html")


# Local development server
if __name__ == "__main__":
    app.run(debug=not is_production)