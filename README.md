# Advocate Website (Informational Indian Legal Portal)

A responsive, production-ready Flask + MySQL web application designed for an Indian advocate / law chamber in accordance with Bar Council of India Rule 36 informational standards.

## Key Features

- **Public Informational Pages**:
  - **Home (`/`)**: Advocate overview, Bar enrolment particulars, photograph (optional), practice area highlights, chamber details, and compliance notice.
  - **About (`/about`)**: Verified profile, academic/professional qualifications, Bar Council enrolment, and practice areas.
  - **Practice Areas (`/practice-areas`)**: Configurable legal categories (`Civil Law`, `Criminal Law`, `Family Law`, `Property Law`, `Corporate Law`, `Consumer Protection`, `Labour and Employment Law`, `Constitutional Law`, and custom entries).
  - **Contact (`/contact`)**: Official chamber address, phone, email, working hours, and validated Google Maps link.
  - **Disclaimer (`/disclaimer`)** & **Privacy Policy (`/privacy-policy`)**: Editable compliance notices.
- **Secure Administrator Dashboard (`/admin/login`, `/admin/dashboard`)**:
  - Werkzeug password hashing, Flask-WTF CSRF protection, HTTP security headers, `HttpOnly`/`SameSite=Lax` session cookies, login rate limiting, and no public admin registration.
  - Full management of advocate profile, qualifications, practice areas (create, edit, enable/hide, delete), office details, website copy, disclaimer/privacy text, image uploads (Pillow-verified, EXIF-stripped, 2 MB limit), and password rotation.

## Project Structure

```text
Web Site - Law/
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── forms.py
│   ├── security.py
│   ├── seed.py
│   ├── models/
│   ├── routes/
│   ├── templates/
│   └── static/
├── migrations/
├── tests/
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
├── AGENTS.md
└── README.md
```

## Local Setup (Windows / Linux)

1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Create MySQL 8+ database**:
   ```sql
   CREATE DATABASE advocate_website CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. **Configure environment variables**:
   Copy `.env.example` to `.env` and fill in your `SECRET_KEY` and MySQL `DATABASE_URL`:
   ```env
   FLASK_ENV=development
   FLASK_APP=run.py
   SECRET_KEY=replace-with-a-long-random-secret
   DATABASE_URL=mysql+pymysql://username:password@localhost:3306/advocate_website
   SESSION_COOKIE_SECURE=False
   ```

4. **Apply database migrations and seed initial data**:
   ```powershell
   flask db upgrade
   flask seed-data
   flask seed-admin
   ```
   `flask seed-admin` prompts securely for username, email, and password (or reads `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` from the environment).

5. **Run locally**:
   ```powershell
   python run.py
   ```

## Running Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Production Deployment (Gunicorn / PythonAnywhere)

1. Set environment variables (`FLASK_ENV=production`, strong random `SECRET_KEY`, production MySQL `DATABASE_URL`, `SESSION_COOKIE_SECURE=True`).
2. Run migrations and seed commands on the production database:
   ```bash
   flask db upgrade
   flask seed-data
   flask seed-admin
   ```
3. Serve with Gunicorn behind an HTTPS reverse proxy (Nginx / platform TLS):
   ```bash
   gunicorn -w 3 -b 0.0.0.0:8000 run:app
   ```
   On PythonAnywhere, point the WSGI configuration file to `from run import app as application` and enable **Force HTTPS** for your custom `.in` or `.com` domain.
4. Schedule automated `mysqldump` backups of `advocate_website` and review the Disclaimer and Privacy Policy content with the advocate prior to launch.
