
# AGENTS.md

# Advocate Website - AI Development Instructions

## 1. Project Overview

Build a professional, modern, responsive Advocate / Law Firm Website for an Indian advocate.

The website must provide accurate professional information, advocate profiles, legal practice areas, office information, and contact details.

The system must include a secure administrator dashboard for managing website content.

The website must be suitable for deployment on a production hosting environment.

### Project Goals

- Create a professional advocate website.
- Build a responsive frontend.
- Develop a Python Flask backend.
- Integrate a MySQL database.
- Implement secure administrator authentication.
- Create a dynamic content management system.
- Prepare the application for cloud hosting.
- Connect a custom domain.
- Enable HTTPS.
- Follow applicable Indian advocate professional-conduct rules.

## 2. Technology Stack

### Frontend
- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Bootstrap Icons

### Backend
- Python 3.11+
- Flask
- Flask-Login
- Flask-WTF
- Flask-SQLAlchemy
- Flask-Migrate
- Gunicorn

### Database
- MySQL 8+
- SQLAlchemy ORM

### Development Tools
- Visual Studio Code
- Git
- GitHub
- MySQL Workbench
- Python Virtual Environment

### Hosting
- PythonAnywhere or another compatible Python hosting provider
- MySQL production database
- Custom domain (.in or .com)
- HTTPS / SSL

## 3. Design Requirements

Use a premium, minimal and professional law-firm design.

### Color Palette

- Primary: (#000000)
- Secondary: (#1F150C)
- Accent: (#412D15)
- Background: (#E1DCC9)
- Text: (#252B35)
- Muted Text: (#6B7280)

### Design Guidelines

- Professional legal-industry appearance.
- Clean typography.
- Consistent spacing.
- Modern navigation.
- Subtle transitions.
- Responsive layouts.
- Accessible color contrast.
- Mobile-first development.
- Avoid excessive animations.
- Avoid unnecessary gradients.
- Do not use generic template designs without customization.

### Responsive Breakpoints

- Mobile: 320px - 767px
- Tablet: 768px - 1023px
- Desktop: 1024px and above

## 4. Website Modules

### 4.1 Home Page

Include:

- Professional navigation bar.
- Advocate introduction.
- Advocate photograph, if supplied.
- Professional information.
- Practice area overview.
- Office information.
- Contact information.
- Professional footer.

Do not include promotional advertising or unsupported claims.

### 4.2 About Page

Include:

- Advocate name.
- Educational qualifications.
- Professional qualifications.
- Bar enrolment information.
- Professional background.
- Areas of legal practice.

Only display information verified and approved by the advocate.

### 4.3 Practice Areas Page

Support the following configurable categories:

- Civil Law
- Criminal Law
- Family Law
- Property Law
- Corporate Law
- Consumer Protection
- Labour and Employment Law
- Constitutional Law

The administrator must be able to manage the displayed practice areas.

Do not imply expertise or specialisation unless verified.

### 4.4 Contact Page

Display:

- Office address.
- Official phone number.
- Professional email address.
- Office working hours, if supplied.
- Google Maps location, if approved.

Do not publish personal information without permission.

### 4.5 Disclaimer Page

Include a professionally reviewed disclaimer explaining:

- Website information is general information.
- Website content does not constitute legal advice.
- Viewing the website does not create an advocate-client relationship.
- Users should not submit confidential documents through ordinary website forms.
- Legal matters require individual consultation.

The advocate must approve the final disclaimer.

### 4.6 Privacy Policy

Include:

- Information collected.
- Purpose of collection.
- Data retention.
- Third-party services.
- User rights.
- Contact information.
- Data protection practices.

Ensure the policy is reviewed for applicable Indian privacy and data-protection requirements.

## 5. Admin Dashboard

Create a secure administrator dashboard.

### Admin Features

1. Secure admin login.
2. Dashboard overview.
3. Manage advocate profile.
4. Manage qualifications.
5. Manage practice areas.
6. Manage office information.
7. Manage website content.
8. Manage website images.
9. Update contact information.
10. Logout.

### Dashboard Requirements

- Protected admin routes.
- Session management.
- Password hashing.
- CSRF protection.
- Input validation.
- Authorization checks.
- Secure file uploads.
- Login error handling.

Never expose administrator credentials in frontend code.

Do not create public registration for administrators.

## 6. Database Architecture

Database name:

advocate_website

### Tables

#### admin_users
- id
- username
- email
- password_hash
- is_active
- created_at
- updated_at

#### advocates
- id
- full_name
- email
- phone
- enrolment_number
- bar_council
- profile_image
- biography
- created_at
- updated_at

#### qualifications
- id
- advocate_id
- degree
- institution
- completion_year
- created_at

#### practice_areas
- id
- title
- description
- is_active
- display_order
- created_at
- updated_at

#### office_details
- id
- office_name
- address
- phone
- email
- working_hours
- map_url
- created_at
- updated_at

### Database Rules

- Use primary keys.
- Use foreign keys.
- Use appropriate data types.
- Add NOT NULL constraints where appropriate.
- Use indexes for frequently searched columns.
- Use database migrations.
- Never store plain-text passwords.
- Use SQLAlchemy ORM.
- Never concatenate user input into SQL queries.
- Use transactions for important database operations.

## 7. Project Folder Structure

Maintain the following architecture:

Advocate_Website/
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── advocate.py
│   │   ├── qualification.py
│   │   ├── practice_area.py
│   │   └── office.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── admin.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── about.html
│   │   ├── practice.html
│   │   ├── contact.html
│   │   ├── disclaimer.html
│   │   │
│   │   └── admin/
│   │       ├── base.html
│   │       ├── login.html
│   │       └── dashboard.html
│   │
│   └── static/
│       ├── css/
│       │   ├── style.css
│       │   └── admin.css
│       │
│       ├── js/
│       │   ├── main.js
│       │   └── admin.js
│       │
│       └── images/
│
├── migrations/
├── tests/
│
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── AGENTS.md

Do not put all application logic inside one Python file.

## 8. Backend Development Standards

- Use Flask application factory pattern.
- Use Blueprints for route organization.
- Separate models, routes and configuration.
- Use environment variables for secrets.
- Use SQLAlchemy ORM.
- Validate all incoming data.
- Handle application errors properly.
- Use reusable functions.
- Avoid duplicate code.
- Use meaningful function and variable names.
- Add docstrings to important functions.

## 9. Frontend Development Standards

- Use semantic HTML.
- Write reusable CSS.
- Keep JavaScript separate from HTML.
- Use Bootstrap 5 components appropriately.
- Ensure responsive navigation.
- Optimize images.
- Add meaningful alt text.
- Include loading and error states where needed.
- Ensure forms are accessible.
- Avoid unnecessary external dependencies.

## 10. Security Requirements

Security is mandatory.

Implement:

- Password hashing using Werkzeug security utilities.
- CSRF protection using Flask-WTF.
- Secure session cookies.
- HTTP security headers.
- SQL injection prevention.
- Input validation.
- Output escaping.
- Secure upload validation.
- File size restrictions.
- Rate limiting for authentication.
- Production secret management.
- Database access restrictions.
- Regular backups.

Production configuration:

- DEBUG = False
- TESTING = False
- SECRET_KEY from environment variables.
- Database credentials from environment variables.
- SESSION_COOKIE_SECURE = True when HTTPS is enabled.
- SESSION_COOKIE_HTTPONLY = True.
- SESSION_COOKIE_SAMESITE = "Lax"

Never commit .env files.

Never expose confidential client information.

## 11. Legal and Professional Compliance

This is an Indian advocate website.

Follow applicable Bar Council of India professional-conduct requirements, including Rule 36.

The website must be informational and not function as an advertising or client-solicitation platform.

Do not implement:

- Promotional advertising.
- Guaranteed legal outcomes.
- Success-rate claims.
- Client testimonials.
- Fake reviews.
- Paid lead generation.
- Misleading expertise claims.
- Ranking or comparison claims.
- Unapproved promotional statements.

Display only permissible, factual professional information.

Before publishing, obtain the advocate's approval and verify applicable Bar Council requirements.

Do not assume that a general contact form or appointment-booking feature is automatically permissible.

## 12. Performance Requirements

- Optimize image sizes.
- Minimize unnecessary JavaScript.
- Use efficient database queries.
- Avoid duplicate database requests.
- Enable production caching where appropriate.
- Use pagination when necessary.
- Keep page loading fast.
- Test on mobile networks.
- Use production-grade WSGI deployment.

## 13. Testing Requirements

Test:

- Homepage rendering.
- Navigation links.
- Advocate profile retrieval.
- Practice area retrieval.
- Admin authentication.
- Admin authorization.
- CRUD operations.
- Database connectivity.
- Form validation.
- CSRF protection.
- File upload validation.
- Mobile responsiveness.
- Production configuration.

Use pytest for automated tests.

Do not consider a feature complete until it has been tested.

## 14. Git and GitHub Standards

Use Git for version control.

Commit message examples:

- Initial project setup
- Add homepage design
- Add advocate profile module
- Integrate MySQL database
- Implement admin authentication
- Add practice area management
- Prepare production deployment

Never commit:

- .env
- Passwords
- Secret keys
- Database dumps containing personal data
- Private documents
- Production credentials

## 15. Hosting and Deployment

Prepare the application for production deployment.

### Deployment Requirements

1. Create a GitHub repository.
2. Configure production environment.
3. Configure MySQL database.
4. Install production dependencies.
5. Configure Gunicorn.
6. Deploy Flask application.
7. Configure domain DNS.
8. Enable HTTPS.
9. Test all production routes.
10. Configure backups.
11. Verify error logging.
12. Test admin security.

### Recommended Hosting

- PythonAnywhere for a beginner-friendly Flask + MySQL deployment.
- Other compatible Python hosting providers may be used.
- Verify current hosting plan capabilities before choosing a provider.

Do not assume local MySQL can be accessed directly from a cloud server.

Use a production database with restricted network access.

Do not run Flask development server in production.

## 16. Environment Variables

Create .env.example with placeholders:

FLASK_ENV=production
SECRET_KEY=replace_with_secure_random_secret
DATABASE_URL=mysql+pymysql://username:password@host:3306/advocate_website

Never include actual production credentials.

Use a secure secret manager or hosting environment variables in production.

## 17. AI Coding Agent Instructions

When developing this project:

1. Inspect the existing project before changing files.
2. Understand the current folder structure.
3. Do not overwrite working code unnecessarily.
4. Build one module at a time.
5. Explain important implementation decisions.
6. Create complete, functional code.
7. Do not provide incomplete placeholder implementations.
8. Test every important feature.
9. Fix errors before moving to the next module.
10. Maintain consistent design.
11. Keep documentation updated.
12. Follow all security and compliance requirements.

Before adding new packages, explain why they are needed.

Do not introduce unnecessary technologies.

Do not use SQLite as the production database.

Do not use Streamlit.

Do not hardcode passwords, API keys or database credentials.

## 18. Development Workflow

Follow this development order:

Phase 1: Project initialization
Phase 2: Environment configuration
Phase 3: Database design
Phase 4: Frontend development
Phase 5: Flask backend
Phase 6: Database integration
Phase 7: Admin authentication
Phase 8: Admin dashboard
Phase 9: Website content management
Phase 10: Security implementation
Phase 11: Testing
Phase 12: GitHub integration
Phase 13: Hosting setup
Phase 14: Domain configuration
Phase 15: HTTPS configuration
Phase 16: Production testing

Complete and verify each phase before proceeding.

## 19. Completion Criteria

The project is complete only when:

- Public pages work correctly.
- The design is responsive.
- Advocate information is dynamically retrieved.
- MySQL integration works.
- Admin login is secure.
- Admin operations work.
- Security checks pass.
- Legal content is approved.
- Application is deployed.
- Custom domain works.
- HTTPS is enabled.
- Production database backups are configured.
- Documentation is complete.

# Final Instruction

Act as a senior full-stack developer.

Prioritize clean architecture, professional UI/UX, secure backend implementation, maintainable code and production readiness.

Develop this application step by step.

Never skip testing, security or deployment preparation.
