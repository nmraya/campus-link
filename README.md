# CampusLink

CampusLink is a student-focused web application designed to help UC Merced students connect with each other, find roommates, discover campus clubs, join study groups, and communicate through direct messaging.

## Features

- User registration and authentication
- User profiles
- Roommate finder
- Study groups
- Campus club discovery
- Direct messaging
- Student dashboard
- Responsive website design

## Tech Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Werkzeug

### Development Tools
- Git
- GitHub
- Visual Studio Code

## Current Project Structure

```text
campus-link/
├── backend/
│   ├── static/
│   │   ├── index.html
│   │   ├── script.js
│   │   └── style.css
│   ├── app.py
│   ├── auth.py
│   ├── database.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

Additional files will be created as individual features are developed.

## Current Progress

### Completed
- GitHub repository setup
- Flask application setup
- SQLite database configuration
- User database model
- User registration API
- User login API
- User logout API
- User profile API
- User profile update API
- Password hashing
- Session-based authentication
- Basic request security
- Frontend and backend connection

### In Development
- Login and registration pages
- User profile page
- Direct messaging
- Roommate finder
- Study groups
- Campus clubs
- Student dashboard
- Website styling
- Deployment

## Team Responsibilities

### Member 1 — Authentication, Profiles & Messaging (Nathan)

- Login and registration
- User profiles
- Direct messaging
- Inbox and conversations
- Shared backend architecture

### Member 2 — Roommate Finder & Clubs

- Roommate listings
- Club discovery
- Search and filters
- Create, edit and delete listings
- Frontend, backend and database models

### Member 3 — Study Groups

- Create and manage study groups
- Search by course
- Join and leave groups
- Display members and meeting details
- Frontend, backend and database models

### Member 4 — Website Design & Dashboard

- Homepage and student dashboard
- Shared navigation bar
- Shared CSS and reusable components
- Overall website design
- Desktop and mobile responsiveness
- Consistent styling across all pages

### Shared Responsibilities

- Feature integration
- Testing and debugging
- Website deployment
- Final demonstration

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/nmraya/campus-link.git
cd campus-link
```

Make sure you have accepted the GitHub collaborator invitation before cloning the repository.

### 2. Navigate to the Backend

```bash
cd backend
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

#### Windows (PowerShell)

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Set the Secret Key

The Flask application requires a secret key for session-based authentication.

#### Windows (PowerShell)

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

#### macOS / Linux

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

The secret key should never be committed to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open the following URL in your browser:

```text
http://localhost:5000
```

The SQLite database will automatically be created when the application starts.

## Existing API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | /api/register | Register a new user |
| POST | /api/login | Log in |
| POST | /api/logout | Log out |
| GET | /api/me | Retrieve current user information |
| PATCH | /api/me | Update current user information |

## API Request Examples

### Register

POST `/api/register`

```json
{
    "username": "student123",
    "email": "student@example.com",
    "password": "Password123"
}
```

### Login

POST `/api/login`

```json
{
    "username": "student123",
    "password": "Password123"
}
```

### Update Profile

PATCH `/api/me`

```json
{
    "major": "Computer Science",
    "graduation_year": 2028
}
```

### Get Current User

GET `/api/me`

Example response:

```json
{
    "id": 1,
    "username": "student123",
    "email": "student@example.com",
    "major": "Computer Science",
    "graduation_year": 2028
}
```

## Database

The application uses SQLite and Flask-SQLAlchemy.

The shared database instance is defined in `database.py`.

### Existing User Model

| Field | Type | Description |
| --- | --- | --- |
| id | Integer | Primary key |
| username | String | Unique username |
| email | String | Unique email address |
| password_hash | String | Hashed password |
| major | String | Student's major |
| graduation_year | Integer | Expected graduation year |

Additional database models should use the existing shared database instance.

```python
from database import db, User
```

Do not create a separate database instance for your feature.

If your database schema changes during development, you may need to recreate your local SQLite database. Only delete your local database if you do not need its existing data.

## Backend Development

Each feature should have its own Python file and Flask Blueprint to keep the application organized.

Suggested files:

```text
backend/
├── app.py
├── auth.py
├── database.py
├── messages.py
├── roommates.py
├── clubs.py
├── study_groups.py
├── requirements.txt
└── static/
```

### Example Blueprint

```python
from flask import Blueprint, jsonify, request, session
from database import db, User

roommates = Blueprint("roommates", __name__)

@roommates.route("/api/roommates", methods=["GET"])
def get_roommates():
    return jsonify({"message": "Roommate listings"})
```

Register your Blueprint in `app.py` before the application starts.

```python
from roommates import roommates

app.register_blueprint(roommates)
```

Coordinate changes to shared files such as `app.py` and `database.py` with the other team members to avoid merge conflicts.

## Authentication

The application uses Flask sessions to identify logged-in users.

To retrieve the current user's ID:

```python
user_id = session.get("user_id")
```

To protect an API endpoint:

```python
if not user_id:
    return jsonify({"error": "Unauthorized"}), 401
```

For features that require authentication:

- Use the current session to identify the user.
- Do not trust user IDs submitted by the frontend.
- Verify ownership before editing or deleting records.
- Validate incoming request data.
- Never return password hashes to the frontend.

## Frontend Development

All frontend files should be placed inside `backend/static/`.

Suggested frontend structure:

```text
static/
├── index.html
├── login.html
├── register.html
├── profile.html
├── dashboard.html
├── roommates.html
├── clubs.html
├── study-groups.html
├── messages.html
├── style.css
├── script.js
├── auth.js
├── profile.js
├── roommates.js
├── clubs.js
├── study-groups.js
└── messages.js
```

This is a suggested structure and may change during development.

Member 4 will establish the shared website design, navigation, colors, fonts, buttons, forms, and reusable CSS components.

All members should use the shared styling when developing their feature pages.

## Connecting the Frontend to the Backend

Use JavaScript's Fetch API to communicate with Flask.

### GET Request

```javascript
fetch("/api/me")
    .then(response => response.json())
    .then(data => console.log(data));
```

### POST Request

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
})
    .then(response => response.json())
    .then(data => console.log(data));
```

Use relative API URLs instead of hardcoding localhost so that requests continue working after deployment.

## GitHub Workflow

Each member should work on their own feature branch instead of directly modifying the main branch.

### Suggested Branches

| Member | Branch |
| --- | --- |
| Member 1 | feature/auth-profile-messaging |
| Member 2 | feature/roommates-clubs |
| Member 3 | feature/study-groups |
| Member 4 | feature/design-dashboard |

### 1. Update Your Local Repository

```bash
git checkout main
git pull origin main
```

### 2. Create Your Feature Branch

For example:

```bash
git checkout -b feature/study-groups
```

### 3. Make Your Changes

Develop and test your assigned feature locally.

### 4. Commit Your Changes

```bash
git add .
git commit -m "Implement study group functionality"
```

### 5. Push Your Branch

```bash
git push -u origin feature/study-groups
```

### 6. Create a Pull Request

- Open the CampusLink repository on GitHub.
- Create a pull request from your feature branch to main.
- Review changes before merging.
- Notify the team when your feature is ready.

### Updating Your Feature Branch

Commit your current changes before updating your branch.

```bash
git checkout main
git pull origin main
git checkout feature/study-groups
git merge main
```

Resolve any merge conflicts before continuing development.

## Development Guidelines

- Keep feature-specific code in separate files.
- Use the shared database instance.
- Use Flask Blueprints for backend features.
- Use relative URLs for API requests.
- Follow the shared website styling.
- Test features before submitting pull requests.
- Communicate changes to shared files.
- Do not commit virtual environments, database files, or secret keys.
- Avoid modifying another member's feature without communicating first.

## Testing

Each member is responsible for testing their own feature.

Testing should include:

- Valid and invalid user input
- Authentication requirements
- Database operations
- API responses
- Frontend and backend integration
- Navigation between pages
- Desktop and mobile layouts

## Deployment

The team will deploy the completed application after integrating all features.

Before deployment:

- Disable Flask debug mode.
- Configure a persistent secret key.
- Enable secure session cookies when using HTTPS.
- Configure database initialization and persistent storage.
- Use a production-ready application server.
- Test all features in the deployed environment.

The deployment platform will be determined by the team.

## Project Timeline

| Date | Milestone |
| --- | --- |
| December 9 | Assign team roles and set up development environments |
| December 10–11 | Individual feature development |
| December 12 | Complete individual features |
| December 13 | Integration, testing and deployment |
| December 14 | Final submission and demonstration |

## Project Information

- University: University of California, Merced
- Course: CSE 108 — Full Stack Web Development
- Semester: Fall 2026
- Project: CampusLink
- Team Size: 4
- Final Submission: December 14, 2026
- Submission Time: 5:00 PM
- Demonstration: 6:30 PM

## Disclaimer and Data Attribution

CampusLink is an independent educational project developed
for CSE 108 at UC Merced.

CampusLink is not affiliated with or endorsed by UC Merced
or CatLife. Preloaded organization listings are based on
publicly available CatLife directory information.

For official and current organization information, visit:
https://ucmerced.presence.io/organizations