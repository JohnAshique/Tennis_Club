# Tennis Club

A small Django web app for managing the members of a tennis club. It lists every member, shows a detail page for each one, and uses the Django admin to add, edit and remove members.

## Features

- Home page with a shared site layout (`master.html`)
- Member list at `/members/`
- Member detail pages at `/members/details/<id>`
- Custom 404 page
- Django admin at `/admin/` for managing members
- Static files served with WhiteNoise

## Data model

`Member` (in `members/models.py`):

| Field | Type |
|---|---|
| `firstname` | Text (max 255) |
| `lastname` | Text (max 255) |
| `phone` | Integer, optional |
| `joined_date` | Date, optional |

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

2. Create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. Install the dependencies:

   ```
   pip install django whitenoise pillow
   ```

4. Set up the database and create an admin user:

   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. Collect static files and start the server:

   ```
   python manage.py collectstatic
   python manage.py runserver
   ```

6. Open http://127.0.0.1:8000/ for the site, or http://127.0.0.1:8000/admin/ to manage members.

> `DEBUG` is set to `False` in `settings.py`. For local development, set it to `True` so you get detailed error pages.
