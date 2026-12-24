# Django legacy application (v2 core)

This is the v1 Django application carried forward into v2. Existing models, migrations, templates, CSS, authentication views, bank balance logic, expense reports, bike documents and bike-trip reports are retained.

Run locally from this directory:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8000
```

Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, and PostgreSQL environment variables for deployment. SQLite is used only when `POSTGRES_HOST` is absent.
