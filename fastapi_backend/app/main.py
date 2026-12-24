import os
import sys
from datetime import date, datetime, timedelta, timezone
import uuid
from decimal import Decimal
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "django_backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "expense.settings")
import django
django.setup()

import jwt
from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone as django_timezone
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from expense_app.models import Bank, ExpensesList, BikeTrip, BikeExpensesList

User = get_user_model()
JWT_SECRET = os.getenv("JWT_SECRET_KEY") or os.getenv("DJANGO_SECRET_KEY", "unsafe-development-only-change-me")
JWT_ALGORITHM = "HS256"
TOKEN_HOURS = int(os.getenv("JWT_TOKEN_HOURS", "12"))

app = FastAPI(title="Expenses v2 API", version="1.0.0", description="FastAPI data-transfer and transaction API backed by the existing Django domain models.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",") if x.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

class LoginInput(BaseModel):
    username: str
    password: str

class ExpenseInput(BaseModel):
    bank: str = Field(min_length=1, max_length=100)
    amount: int = Field(default=0, ge=0)
    extra_amount: Decimal = Field(default=Decimal("0"), ge=0)
    description: str = Field(default="", max_length=1000)
    date: Optional[date] = None
    opening_balance: Optional[int] = Field(default=None, ge=0)

class BankInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class TransferInput(BaseModel):
    from_bank: str = Field(min_length=1, max_length=100)
    to_bank: str = Field(min_length=1, max_length=100)
    amount: int = Field(gt=0)

class BikeTripInput(BaseModel):
    date: Optional[date] = None
    petrol_amount: int = Field(default=0, ge=0)
    start_trip: int = Field(default=0, ge=0)
    end_trip: int = Field(default=0, ge=0)
    mileage: int = Field(default=0, ge=0)

def issue_token(user):
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user.pk), "iat": now, "exp": now + timedelta(hours=TOKEN_HOURS)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    try:
        payload = jwt.decode(authorization[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = User.objects.get(pk=int(payload["sub"]), is_active=True)
    except (jwt.PyJWTError, ValueError, User.DoesNotExist, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired access token")
    return user

def expense_json(row):
    return {
        "id": row.id, "date": row.date.isoformat(), "bank": row.bank,
        "amount": int(row.amount), "extra_amount": str(row.extra_amount),
        "total_amount": int(row.total_amount), "balance_amount": int(row.balance_amount),
        "description": row.description, "is_transfer": row.is_transfer,
    }

@app.get("/health")
def health():
    return {"status": "ok", "service": "expenses-fastapi"}

@app.post("/api/v1/auth/login")
def login(data: LoginInput):
    user = authenticate(username=data.username, password=data.password)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"access_token": issue_token(user), "token_type": "bearer", "expires_in": TOKEN_HOURS * 3600,
            "user": {"id": user.pk, "username": user.get_username(), "email": user.email}}

@app.get("/api/v1/auth/me")
def me(user=Depends(current_user)):
    return {"id": user.pk, "username": user.get_username(), "email": user.email,
            "profile_picture": user.profile_picture.url if user.profile_picture else None}

@app.get("/api/v1/banks")
def banks(user=Depends(current_user)):
    names = ExpensesList.objects.filter(user=user).values_list("bank", flat=True).distinct().order_by("bank")
    master = list(Bank.objects.values_list("name", flat=True).order_by("name"))
    return {"items": sorted(set(master).union(names))}

@app.post("/api/v1/banks", status_code=201)
def add_bank(data: BankInput, user=Depends(current_user)):
    name = data.name.strip().upper()
    if not name:
        raise HTTPException(400, "Bank name is required")
    bank, created = Bank.objects.get_or_create(name=name)
    return {"id": bank.pk, "name": bank.name, "created": created}

@app.get("/api/v1/expenses")
def list_expenses(month: Optional[int] = None, bank: Optional[str] = None,
                  search: Optional[str] = None, limit: int = 50, offset: int = 0,
                  user=Depends(current_user)):
    qs = ExpensesList.objects.filter(user=user)
    if month:
        if month < 1 or month > 12: raise HTTPException(400, "month must be between 1 and 12")
        qs = qs.filter(date__month=month)
    if bank: qs = qs.filter(bank__iexact=bank.strip())
    if search: qs = qs.filter(description__icontains=search.strip())
    total = qs.count()
    rows = qs.order_by("-date", "-id")[offset:offset + min(limit, 200)]
    return {"count": total, "items": [expense_json(x) for x in rows]}

@app.post("/api/v1/expenses", status_code=201)
def create_expense(data: ExpenseInput, user=Depends(current_user)):
    bank_name = data.bank.strip().upper()
    if data.amount == 0 and data.extra_amount == 0:
        raise HTTPException(400, "Enter an expense amount or income amount")
    with transaction.atomic():
        last = ExpensesList.objects.select_for_update().filter(user=user, bank__iexact=bank_name).order_by("-id").first()
        if last is None and data.opening_balance is None:
            raise HTTPException(400, "opening_balance is required for the first entry in a bank")
        opening = int(last.balance_amount) if last else int(data.opening_balance or 0)
        running = opening + int(data.extra_amount) - data.amount
        row = ExpensesList.objects.create(
            user=user, bank=bank_name, amount=data.amount, extra_amount=data.extra_amount,
            total_amount=int(last.total_amount) if last else int(data.opening_balance or 0),
            balance_amount=running, description=data.description.strip(),
            date=(data.date if data.date else django_timezone.localdate()),
        )
    return expense_json(row)

@app.post("/api/v1/transfers", status_code=201)
def create_transfer(data: TransferInput, user=Depends(current_user)):
    source, target = data.from_bank.strip().upper(), data.to_bank.strip().upper()
    if source == target: raise HTTPException(400, "Source and destination banks must differ")
    with transaction.atomic():
        source_last = ExpensesList.objects.select_for_update().filter(user=user, bank__iexact=source).order_by("-id").first()
        target_last = ExpensesList.objects.select_for_update().filter(user=user, bank__iexact=target).order_by("-id").first()
        source_balance = int(source_last.balance_amount) if source_last else 0
        target_balance = int(target_last.balance_amount) if target_last else 0
        if data.amount > source_balance: raise HTTPException(400, "Insufficient source-bank balance")
        transfer_reference = uuid.uuid4()
        debit = ExpensesList.objects.create(user=user, bank=source, amount=data.amount, extra_amount=0,
            total_amount=int(source_last.total_amount) if source_last else 0,
            balance_amount=source_balance-data.amount, description=f"Transferred to {target}",
            is_transfer=True, transfer_reference=transfer_reference)
        credit = ExpensesList.objects.create(user=user, bank=target, amount=0, extra_amount=data.amount,
            total_amount=int(target_last.total_amount) if target_last else 0,
            balance_amount=target_balance+data.amount, description=f"Received from {source}",
            is_transfer=True, transfer_reference=transfer_reference)
    return {"transfer_id": f"{debit.pk}:{credit.pk}", "debit": expense_json(debit), "credit": expense_json(credit)}

@app.get("/api/v1/dashboard")
def dashboard(user=Depends(current_user)):
    rows = ExpensesList.objects.filter(user=user)
    ordinary = rows.filter(is_transfer=False)
    totals = ordinary.aggregate(expenses=Sum("amount"), income=Sum("extra_amount"))
    by_bank = []
    for name in rows.values_list("bank", flat=True).distinct():
        last = rows.filter(bank__iexact=name).order_by("-id").first()
        by_bank.append({"bank": name, "balance": int(last.balance_amount) if last else 0})
    current_balance = sum(item["balance"] for item in by_bank)
    return {"total_expense": int(totals["expenses"] or 0), "total_income": str(totals["income"] or 0),
            "current_balance": current_balance, "accounts": by_bank,
            "recent": [expense_json(x) for x in rows.order_by("-date", "-id")[:8]]}

@app.get("/api/v1/bike/trips")
def bike_trips(from_date: Optional[str] = None, to_date: Optional[str] = None, user=Depends(current_user)):
    qs = BikeTrip.objects.filter(user=user)
    if from_date: qs = qs.filter(date__gte=from_date)
    if to_date: qs = qs.filter(date__lte=to_date)
    items = [{"id":x.id,"date":x.date.isoformat(),"petrol_amount":x.petrol_amount,
              "start_trip":x.start_trip,"end_trip":x.end_trip,"km_travelled":x.km_travelled,"mileage":x.mileage}
             for x in qs.order_by("-date","-created_at")]
    return {"count":len(items),"items":items}

@app.post("/api/v1/bike/trips", status_code=201)
def add_bike_trip(data: BikeTripInput, user=Depends(current_user)):
    if data.end_trip and data.start_trip and data.end_trip < data.start_trip:
        raise HTTPException(400, "End odometer must not be less than start odometer")
    row = BikeTrip.objects.create(user=user,date=data.date if data.date else django_timezone.localdate(),
        petrol_amount=data.petrol_amount,start_trip=data.start_trip,end_trip=data.end_trip,mileage=data.mileage)
    return {"id":row.id,"date":row.date.isoformat(),"petrol_amount":row.petrol_amount,
            "start_trip":row.start_trip,"end_trip":row.end_trip,"km_travelled":row.km_travelled,"mileage":row.mileage}

@app.get("/api/v1/reports/expenses")
def expense_report(from_date: Optional[str] = None, to_date: Optional[str] = None,
                   bank: Optional[str] = None, user=Depends(current_user)):
    qs = ExpensesList.objects.filter(user=user)
    if from_date: qs=qs.filter(date__gte=from_date)
    if to_date: qs=qs.filter(date__lte=to_date)
    if bank: qs=qs.filter(bank__iexact=bank)
    ordinary=qs.filter(is_transfer=False)
    totals=ordinary.aggregate(expenses=Sum("amount"),income=Sum("extra_amount"))
    return {"count":qs.count(),"total_expense":int(totals["expenses"] or 0),
            "total_income":str(totals["income"] or 0),"items":[expense_json(x) for x in qs.order_by("-date","-id")[:1000]]}
