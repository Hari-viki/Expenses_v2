# Architecture

## High-level topology

```text
Browser
  |
  v
React + TypeScript (frontend)
  |                         |
  | auth/admin workflows    | transaction/analytics workflows
  v                         v
Django Core               FastAPI Service
  |                         |
  +-----------+-------------+
              |
       PostgreSQL
              |
       Redis / Celery
              |
   Financial-data adapters
```

## Responsibilities

### Django Core
Owns user identity, authentication, Django admin, account and category master data, user preferences, and administrative workflows. Django is the authority for these records.

### FastAPI Service
Owns transaction commands and queries, transfer workflows, analytics endpoints, import/export orchestration, bank-provider adapters, and sync ingestion. It validates ownership and authorization on every user-scoped request.

### React
Provides the responsive user interface. API calls are isolated in a typed client layer; access tokens must not be written to local storage without an explicit threat-model decision.

### PostgreSQL ownership
A shared PostgreSQL server is used initially to simplify local deployment. Logical ownership is mandatory:
- Django-owned tables are migrated and written by Django.
- FastAPI-owned tables are migrated and written by FastAPI.
- Cross-service operations call the owning service rather than writing its tables directly.
- Separate database schemas or database roles should be introduced before production to enforce this boundary.

## Financial data invariants

- Store monetary values as fixed-precision decimal or integer minor units, never binary floating point.
- Every transaction is associated with a user and account.
- A transfer is represented as a linked debit/credit pair and is excluded from income/expense totals.
- Persist provider transaction identifiers and enforce idempotency on imports/sync.
- Store timestamps in UTC and render them in the user's configured timezone.
- Use append-only audit events for high-impact financial changes.

## Bank synchronisation

A provider adapter must implement consent initiation, callback validation, token refresh, transaction pagination, idempotent upsert, revocation, and error-state reporting. Encrypt provider tokens at rest and never request bank login passwords, UPI PINs, card PINs, or OTPs. Support CSV import and manual entry as alternatives.

## Migration from v1

1. Take a verified backup of the v1 database and uploaded media.
2. Export users, accounts/banks, categories, expense/income entries, transfers, and bike trips.
3. Map legacy records to stable external IDs and preserve original timestamps/descriptions.
4. Import in dry-run mode, then in a transaction where feasible.
5. Reconcile opening balances, per-account balances, income/expense totals, and transfer pairs.
6. Migrate profile/bike documents separately with access controls and file validation.
7. Keep v1 read-only until the new system has passed reconciliation and user acceptance.

Never migrate by directly sharing the v1 database or editing the v1 repository.
