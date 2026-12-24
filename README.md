# Expenses Platform v2

A modular personal-finance and expense-management platform built with **Django**, **FastAPI**, and **React + TypeScript**.

> This repository is the v2 implementation. The original `Hari-viki/Expenses` v1 repository remains separate and unchanged.

## Architecture

- **Django core** — identity, authentication, admin, user preferences, accounts, categories, and master data.
- **FastAPI service** — transaction APIs, transfers, analytics, provider integrations, and bank-sync ingestion.
- **React + TypeScript** — responsive application UI.
- **PostgreSQL** — shared database with explicit ownership boundaries between services.
- **Redis + Celery** — background jobs and scheduled sync tasks.
- **Docker Compose** — local development services.

### Service ownership

Django is the authority for users and administrative/master data. FastAPI owns transaction-oriented APIs and integration workflows. Both services may use the same PostgreSQL instance, but each table has one owning service; cross-service writes must go through the owning service's API or an explicitly defined application service. Do not let two ORMs independently mutate the same tables.

## Planned repository layout

```text
.
├── backend/
│   ├── django_core/
│   └── fastapi_service/
├── frontend/
├── infra/
├── docs/
├── scripts/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Local development

Prerequisites: Docker Engine and Docker Compose.

1. Copy `.env.example` to `.env` and set strong local-only secrets.
2. Start infrastructure and application services:

   ```bash
   docker compose up --build
   ```

3. Open the React app at http://localhost:5173.
4. Django admin is at http://localhost:8000/admin/.
5. FastAPI docs are at http://localhost:8001/docs.

The repository is being structured around the existing v1 Django implementation. V2 preserves its domain model and workflows, introduces FastAPI as the API boundary for data access and transfer, and adopts React for the new client.

## Bank and UPI synchronisation

Automatic bank transaction retrieval requires an authorised financial-data provider, explicit user consent, and provider-issued access tokens. This project must not collect or store bank passwords, card PINs, UPI PINs, or OTPs. Provider credentials must be encrypted at rest, scoped to the minimum permissions, and refresh/revocation flows must be implemented by provider adapters. CSV import and manual entry remain available as fallbacks.

## Data migration from v1

Migration will be an explicit, repeatable export/import process with backups, dry-run support, idempotency, and balance reconciliation. Paired self-transfers must remain paired and must not be counted as income or expense. Bike-trip records and related uploaded documents require separate migration and verification steps.

## Security

Never commit `.env`, production credentials, bank-provider tokens, personal financial exports, or uploaded identity/vehicle documents.
