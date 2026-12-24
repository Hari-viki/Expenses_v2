# Expenses v2

A continuation of [Expenses v1](https://github.com/Hari-viki/Expenses), preserving its Django domain and existing workflows while adding FastAPI as a JSON/data-transfer layer and React as the frontend. The original v1 repository remains unchanged.

## Architecture

- django_backend: original Django models, migrations, views, templates, CSS, authentication, admin and media handling.
- fastapi_backend: versioned APIs backed by the same Django ORM and user model.
- frontend: React + TypeScript UI for login, dashboard, transactions, self transfers, bike trips and reports.
- PostgreSQL: Django is the single schema and migration owner.

## Run locally

1. Copy .env.example to .env and set strong unique secrets.
2. Run docker compose up --build.
3. Open React at http://localhost:5173, Django admin at http://localhost:8000/admin/, and FastAPI docs at http://localhost:8001/docs.
4. Create an administrator with docker compose exec django python manage.py createsuperuser.

## API

FastAPI supports login with existing Django credentials, current-user lookup, banks, income/expense entries, atomic paired self transfers, dashboard balances, bike trips and expense reports. Protected endpoints require a bearer token. See docs/API.md.

## Migration

The original v1 migrations, models, views, templates and static CSS are copied under django_backend. Review docs/V1_TO_V2.md before migrating data. Back up the v1 database and media, use a staging copy, and reconcile per-bank balances and transfer pairs before cutover.

Automatic bank/UPI sync is not yet implemented. It requires a supported authorised financial-data provider and explicit consent. Never store bank passwords, UPI PINs, card PINs or OTPs.
