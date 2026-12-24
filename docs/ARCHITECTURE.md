# Architecture and ownership

React + TypeScript communicates with FastAPI over versioned JSON APIs. FastAPI authenticates using the existing Django user model and reads/writes the existing Django domain models through the Django ORM. Django remains the only database schema and migration authority. PostgreSQL is shared; FastAPI must not create a second set of transaction or account tables.

Financial invariants: money uses integer rupees or Decimal; every record is user-scoped; self transfers create paired debit/credit entries in one database transaction; transfer rows carry is_transfer and transfer_reference metadata and are excluded from income/expense analytics; the first transaction in a bank requires an opening balance. Provider sync must be consent-based, encrypted, revocable, idempotent and auditable.
