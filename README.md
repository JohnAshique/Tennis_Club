# Tennis Club

A small Django web app for managing the members of a tennis club. It lists every member, shows a detail page for each one, and uses the Django admin to add, edit and remove members.

## Features

- Home page with club information, membership plans and fees
- Public member sign-up with validation, duplicate-email checks, photo upload and offline payment details (bank transfer or clubhouse) with a payment reference
- Member list at `/members/` and public member profiles at `/members/details/<id>` (private contact details are never shown publicly)
- Django admin at `/admin/` with grouped fields, filters and search for managing members, fees and status
- Custom 404 page
- Static files served with WhiteNoise
- Automated tests for the pages, sign-up form, admin and photo uploads

## Data model

`Member` (in `members/models.py`) holds:

- **Basic details:** name, phone, date of birth, joined date, photo
- **Contact (admin only):** email, address, emergency contact
- **Membership:** plan (junior, adult, senior, family), status, expiry, fees paid, payment method
- **Tennis:** skill level, playing hand, singles/doubles preference, coach

Yearly fees are defined once in `Member.FEES` and used by both the home page and the sign-up page.

## Tech stack

- Python 3.14
- Django 6.1
- SQLite
- WhiteNoise

## Project structure

```
my_tennis_club/
├── manage.py
├── my_tennis_club/      # project settings, root URLs, WSGI/ASGI
├── members/             # the members app
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── migrations/
│   └── templates/       # HTML templates
├── mystaticfiles/       # site-wide CSS
└── productionfiles/     # collected static files (generated)
```

## Getting started

1. Clone the repo and go into the project folder:

   ```
   git clone https://github.com/JohnAshique/Tennis_Club.git
   cd Tennis_Club/my_tennis_club
   ```

2. Create and activate a virtual environment, then install the dependencies:

   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   pip install -r requirements.txt
   ```

3. Set the environment variables (see `.env.example`). For local development:

   ```
   # Windows (PowerShell)
   $env:DJANGO_DEBUG = "True"

   # macOS / Linux
   export DJANGO_DEBUG=True
   ```

   With `DJANGO_DEBUG=True` a temporary secret key is generated for you. In production, set `DJANGO_SECRET_KEY` to a long random value and `DJANGO_ALLOWED_HOSTS` to your domain; the app refuses to start without a secret key when debug is off.

4. Set up the database and create an admin user:

   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. Start the server:

   ```
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/ for the site, or http://127.0.0.1:8000/admin/ to manage members.

## Running the tests

```
python manage.py test members
```

## Deployment notes

- Run `python manage.py collectstatic` to build the static files that WhiteNoise serves.
- Uploaded member photos are served by Django, which is fine for a small site; use proper file storage for anything larger.
