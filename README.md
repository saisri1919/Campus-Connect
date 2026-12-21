# CampusConnect — Student Information & Complaint Portal

A starter full-stack project using HTML, CSS, JavaScript, Python Flask and SQLite.

## Features
- Student registration and login (passwords are hashed)
- Student dashboard and editable profile
- Personal, academic and guardian details
- Complaint submission and status tracking
- Admin dashboard to view students and update complaint statuses
- SQLite database created automatically on first run

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv venv` then `venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start the server: `python app.py`
6. Open `http://127.0.0.1:5000`.

## Demo administrator
- Username: `admin`
- Password: `Admin@12345`

Change this demo password and set a strong random `SECRET_KEY` before using the application beyond local testing. The demo admin is created automatically on first database initialization.

## Database
SQLite database file: `instance/student_portal.db` (created automatically by Flask-SQLAlchemy).

## Important production notes
This is an educational starter, not a production-ready student-record system. Before real deployment, add CSRF protection, rate limiting, secure cookie settings, HTTPS, role-based authorization for every record, audit logs, backups, file-upload validation/storage, password reset, and institutional privacy/access controls. Do not store sensitive identity documents or real student data in an unsecured demo deployment. Attendance and CGPA are manually entered in this starter; connect them to the institution's authoritative systems if required.
