# Student Voice · Cybersecurity Workshop Feedback

A responsive Flask application that collects student details and workshop feedback, then stores submissions in MySQL.

## Requirements

- Python 3.10 or newer
- MySQL server and a database (for example, `student_feedback`)

## Run locally

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your MySQL connection string and a private `SECRET_KEY`. The application loads these values from `.env` automatically. Then start the app:

```powershell
flask --app app run --debug
```

Create the MySQL database before starting the app. On startup, the app creates the feedback table if it does not already exist. Do not use Flask debug mode in production.

The form requires name, email, branch, year, roll number, ratings for workshop content, speaker clarity, hands-on activities, pace, and overall experience, plus a comment. Ratings use a 1–5 scale. Missing or invalid entries receive a message beside the relevant field.
