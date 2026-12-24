"""Export v1-compatible Django domain data to a local JSON backup.

Run from repository root after installing django_backend requirements:
  SQLITE_PATH=/absolute/path/to/v1/db.sqlite3 PYTHONPATH=django_backend python scripts/export_v1_data.py --output /secure/path/expenses-export.json

The export contains personal financial data and password hashes. Keep it private,
encrypt it at rest, and never commit the output to Git.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "django_backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "expense.settings")

import django
django.setup()
from django.contrib.auth import get_user_model
from expense_app.models import Bank, BikeExpensesList, BikeTrip, ExpensesList

def serialize(model, fields):
    return list(model.objects.values(*fields))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    User = get_user_model()
    payload = {
        "format_version": 1,
        "users": serialize(User, ["id", "username", "email", "password", "first_name", "last_name", "is_active", "is_staff", "is_superuser", "date_joined", "last_login", "profile_picture"]),
        "banks": serialize(Bank, ["id", "name"]),
        "expenses": serialize(ExpensesList, ["id", "user_id", "bank", "date", "total_amount", "amount", "balance_amount", "extra_amount", "description"]),
        "bike_expenses": serialize(BikeExpensesList, ["id", "user_id", "bike_image", "date", "petrol_amount", "start_trip", "end_trip", "mileage", "licence_image", "rc_image", "insurance_image"]),
        "bike_trips": serialize(BikeTrip, ["id", "user_id", "date", "petrol_amount", "start_trip", "end_trip", "mileage", "created_at"]),
    }
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")
    print(f"Exported {len(payload['users'])} users, {len(payload['expenses'])} expenses, {len(payload['bike_trips'])} bike trips to {output}")

if __name__ == "__main__":
    main()
