"""Import a v1 JSON export into the v2 database.

Run after configuring the v2 database and applying migrations:
  PYTHONPATH=django_backend python scripts/import_v1_data.py --input /secure/path/expenses-export.json

The script refuses to run against a non-empty target unless --allow-nonempty is passed.
Copy the v1 media directory separately; this script preserves stored relative file names.
"""
import argparse
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "django_backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "expense.settings")

import django
django.setup()

from django.contrib.auth import get_user_model
from django.core.management.color import no_style
from django.db import connection, transaction
from expense_app.models import Bank, BikeExpensesList, BikeTrip, ExpensesList

def parse_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])

def parse_datetime(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--allow-nonempty", action="store_true")
    args = parser.parse_args()
    payload = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8"))
    if payload.get("format_version") != 1:
        raise SystemExit("Unsupported export format version")

    User = get_user_model()
    if not args.allow_nonempty and (User.objects.exists() or ExpensesList.objects.exists() or BikeTrip.objects.exists()):
        raise SystemExit("Target database is not empty. Use a fresh database or pass --allow-nonempty after backup.")

    with transaction.atomic():
        for row in payload.get("users", []):
            values = dict(row)
            values.pop("id", None)
            values["date_joined"] = parse_datetime(values.get("date_joined"))
            values["last_login"] = parse_datetime(values.get("last_login"))
            User.objects.update_or_create(pk=row["id"], defaults=values)

        for row in payload.get("banks", []):
            values = dict(row)
            values.pop("id", None)
            Bank.objects.update_or_create(pk=row["id"], defaults=values)

        for row in payload.get("expenses", []):
            values = dict(row)
            values.pop("id", None)
            values["date"] = parse_date(values.get("date"))
            description = values.get("description") or ""
            values["is_transfer"] = description.startswith(("Transferred to", "Received from"))
            values["transfer_reference"] = None
            ExpensesList.objects.update_or_create(pk=row["id"], defaults=values)

        for row in payload.get("bike_expenses", []):
            values = dict(row)
            values.pop("id", None)
            values["date"] = parse_date(values.get("date"))
            BikeExpensesList.objects.update_or_create(pk=row["id"], defaults=values)

        for row in payload.get("bike_trips", []):
            values = dict(row)
            values.pop("id", None)
            values["date"] = parse_date(values.get("date"))
            values["created_at"] = parse_datetime(values.get("created_at"))
            BikeTrip.objects.update_or_create(pk=row["id"], defaults=values)

        models = [User, Bank, ExpensesList, BikeExpensesList, BikeTrip]
        with connection.cursor() as cursor:
            for statement in connection.ops.sequence_reset_sql(no_style(), models):
                cursor.execute(statement)

    print("Import completed. Reconcile user counts, bank balances, transaction totals, transfer pairs and bike-trip records before using the system.")

if __name__ == "__main__":
    main()
