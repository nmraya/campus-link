# CampusLink

## Overview

CampusLink is a centralized student platform designed to help UC Merced students connect with one another, find roommates, form study groups, discover campus clubs, and communicate through direct messaging.

## Features

### Completed
- User registration and authentication
- Password hashing and salting
- Session management
- User profile retrieval and editing
- Database integration
- Input validation and basic request security
- Modular backend architecture

### Planned
- Login and registration pages
- Student profiles
- Student dashboard
- Roommate finder
- Study groups
- Club discovery
- Direct messaging
- Responsive website design

## Tech Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Database: SQLite, SQLAlchemy
- Authentication: Flask sessions, Werkzeug
- Version Control: Git, GitHub

The frontend and backend are served through a single Flask application.

## Project Structure

```text
campus-link/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── auth.py
│   ├── requirements.txt
│   ├── static/
│   │   ├── index.html
│   │   ├── style.css
│   │   └── script.js
│   ├── instance/
│   └── venv/
├── .gitignore
└── README.md
```

- `app.py`: Main Flask application, configuration, security, and Blueprint registration.
- `database.py`: Shared database connection and User model.
- `auth.py`: Authentication and profile API endpoints.
- `static/`: Frontend HTML, CSS, and JavaScript files.
- `instance/`: Local SQLite database.
- `venv/`: Python virtual environment.

Additional feature files will be created during development.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/nmraya/campus-link.git
cd campus-link/backend
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Generate a secret key

Windows PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

macOS/Linux:

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

The secret key is required for session authentication. Do not commit it to GitHub.

### 6. Start the application

```bash
python app.py
```

Open http://localhost:5000 in your browser.

The local database is automatically created when the application starts.

## API Endpoints

| Method | Endpoint | Description | Authentication Required |
|---|---|---|---|
| GET | / | Homepage | No |
| POST | /api/register | Register a user | No |
| POST | /api/login | Log in | No |
| POST | /api/logout | Log out | No |
| GET | /api/me | Retrieve current profile | Yes |
| PATCH | /api/me | Update current profile | Yes |

### Registration

```json
{
    "username": "student123",
    "email": "student@example.com",
    "password": "Password123"
}
```

### Login

```json
{
    "username": "student123",
    "password": "Password123"
}
```

### Profile Update

```json
{
    "major": "Computer Science",
    "graduation_year": 2028
}
```

Users can update their username, email, major, and graduation year.

## Backend Development

Each feature should be implemented in a separate Python file using Flask Blueprints.

Example:

```python
from flask import Blueprint, jsonify, request, session
from database import db, User

roommates = Blueprint("roommates", __name__)

@roommates.route("/api/roommates", methods=["GET"])
def get_roommates():
    return jsonify([])
```

The Blueprint must then be imported and registered in `app.py`:

```python
from roommates import roommates

app.register_blueprint(roommates)
```

Register all feature Blueprints before the application starts and creates database tables.

### Database Access

Use the existing shared database connection:

```python
from database import db, User
```

Do not create another SQLAlchemy instance.

### Authentication

Use the existing session to identify the authenticated user:

```python
user_id = session.get("user_id")

if not user_id:
    return jsonify({"error": "Unauthorized"}), 401
```

Always verify ownership before allowing users to edit or delete records. Do not trust user IDs supplied by the frontend to identify the authenticated user.

## Frontend Development

Place all HTML, CSS, and JavaScript files inside `backend/static/`.

Use relative URLs when communicating with the backend.

Example GET request:

```javascript
fetch("/api/me")
    .then(response => response.json())
    .then(data => console.log(data));
```

Example POST request:

```javascript
fetch("/api/login", {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify({
        username: "student123",
        password: "Password123"
    })
});
```

Session cookies are automatically included in same-origin requests.

## Proposed Team Responsibilities

| Member | Responsibilities | Branch |
|---|---|---|
| Member 1 | Authentication, profiles, direct messaging | feature/auth-profile |
| Member 2 | Roommate finder | feature/roommates |
| Member 3 | Study groups | feature/study-groups |
| Member 4 | Clubs, dashboard, shared styling | feature/clubs-dashboard |

Each member is responsible for the frontend, backend, database models, and testing associated with their assigned feature.

Integration, deployment, and final testing are shared responsibilities.

## Git Workflow

### Update your local repository

```bash
git checkout main
git pull origin main
```

### Create your feature branch

```bash
git checkout -b feature/feature-name
```

### Commit changes

```bash
git add .
git commit -m "Describe your changes"
```

### Push your branch

```bash
git push -u origin feature/feature-name
```

Create a pull request on GitHub when your feature is ready for review.

## Development Guidelines

- Work on your assigned feature branch.
- Keep feature routes in separate Blueprint files.
- Use the shared database and authentication system.
- Coordinate changes to shared files.
- Validate user input on the backend.
- Test features before merging.
- Do not commit virtual environments, local databases, or secret keys.
- Maintain consistent styling throughout the website.

## Project Status

The authentication and profile backend has been implemented and locally tested. The application uses a modular Flask architecture and serves frontend files directly.

Remaining features, browser integration, and production deployment are under development.

The current server and security configuration are intended for local development and must be updated before production deployment.

## Course

UC Merced — CSE 108: Full Stack Web Development

Fall 2026