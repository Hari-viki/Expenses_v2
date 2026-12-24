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
