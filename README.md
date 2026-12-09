# CampusLink

## Overview

CampusLink is a student-focused web application designed to help UC Merced students connect with one another and access campus-related information in one centralized platform.

The goal is to simplify student life by providing features such as roommate finding, club discovery, and study group formation.

## Features

### Completed
- User registration
- User login and logout
- Secure password hashing and salting
- Session-based authentication
- User profile management
- Database integration
- Input validation
- Basic request security

### Planned
- Student dashboard
- Roommate finder
- Club discovery
- Study groups
- Campus events and resources
- Responsive user interface

## Tech Stack

### Frontend (Planned)
- React
- Vite
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-CORS
- Werkzeug

### Database
- SQLite

### Version Control
- Git
- GitHub

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/nmraya/campus-link.git
cd campus-link
```

### 2. Navigate to the backend

```bash
cd backend
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Generate a secret key

Windows PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

macOS/Linux:

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

The secret key is required for session authentication. Do not commit it to GitHub. It must be set again when opening a new terminal.

### 7. Run the backend

```bash
python app.py
```

The backend will be available at:

http://localhost:5000

The local SQLite database is automatically created when the application starts.

## API Endpoints

| Method | Endpoint | Description | Authentication Required |
|---|---|---|---|
| GET | / | Backend welcome message | No |
| POST | /api/register | Register a new user | No |
| POST | /api/login | Log in | No |
| POST | /api/logout | Log out | No |
| GET | /api/me | Retrieve current user profile | Yes |
| PATCH | /api/me | Update current user profile | Yes |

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

### Retrieve Profile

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

### Update Profile

PATCH `/api/me`

```json
{
  "major": "Computer Science",
  "graduation_year": 2028
}
```

Users can update their username, email, major, and graduation year.

### Logout

POST `/api/logout`

Clears the current user session.

## Frontend Integration

The backend currently allows requests from:

http://localhost:5173

When making authenticated requests from the frontend, include credentials:

```javascript
fetch("http://localhost:5000/api/me", {
    method: "GET",
    credentials: "include"
});
```

For JSON requests, include the following header:

```javascript
headers: {
    "Content-Type": "application/json"
}
```

Use localhost consistently for both the frontend and backend.

## Git Workflow

Always create a separate branch when developing a new feature.

### Update your local repository

```bash
git checkout main
git pull origin main
```

### Create a feature branch

```bash
git checkout -b feature/feature-name
```

### Commit your changes

```bash
git add .
git commit -m "Describe your changes"
```

### Push your branch

```bash
git push -u origin feature/feature-name
```

Once your feature is completed, open a pull request on GitHub for review before merging into main.

Avoid pushing unfinished features directly to main.

## Development Guidelines

- Test your features before submitting a pull request.
- Communicate before modifying shared backend files.
- Do not commit virtual environments, database files, or secret keys.
- Validate user input on the backend.
- Keep code organized and readable.
- Pull the latest changes regularly.

## Project Status

The authentication and user profile backend has been implemented and locally tested. Additional features, frontend development, integration testing, and production deployment are in progress or planned.

The current backend configuration is intended for local development and must be updated before production deployment.

## Course

UC Merced — CSE 108: Full Stack Web Development

Fall 2026