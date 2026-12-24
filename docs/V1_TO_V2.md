# V1 to V2 migration

The Django project under django_backend retains the v1 model names, migration history, views, templates and CSS. Do not connect the initial v2 deployment directly to the live v1 database.

1. Take a full database backup and a separate copy of the v1 media directory.
2. Restore the backup to a staging database.
3. Run v2 Django migrations against staging.
4. Compare user counts, banks, expense rows, bike expense records and bike trips.
5. Reconcile each bank's latest balance_amount and verify all linked transfer pairs.
6. Migration 0020 flags legacy transfer descriptions so transfers are excluded from income/expense analytics.
7. Copy media files separately, preserve relative paths, and verify access permissions.
8. Keep v1 read-only until acceptance checks pass.

For the first migration, a database dump/restore is preferable to CSV because it preserves primary keys, foreign keys, password hashes and migration state. Never commit financial exports or media files.

## SQLite v1 export and PostgreSQL v2 import

From the v2 repository, with Django requirements installed and POSTGRES_HOST unset, point the exporter at the local v1 SQLite database file:

    SQLITE_PATH=/absolute/path/to/Expenses/db.sqlite3 PYTHONPATH=django_backend python scripts/export_v1_data.py --output /secure/path/expenses-export.json

The export includes user password hashes and personal financial records. Protect the JSON file and do not commit it. Start v2 and apply migrations, then import into its PostgreSQL database:

    docker compose exec django python manage.py migrate
    docker compose exec django python /app/scripts/import_v1_data.py --input /secure/path/expenses-export.json

For Docker, mount or copy the export file into the container at the chosen path. Copy the v1 media directory separately into django_backend/media while preserving file paths. Use a clean staging database first and reconcile all balances before production cutover.
