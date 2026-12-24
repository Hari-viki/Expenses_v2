# Delivery roadmap

## Phase 1 — Foundation
- Repository structure, local Docker stack, Django core, FastAPI health endpoint, React shell.
- Environment configuration and CI checks.
- Explicit service ownership and API versioning.

## Phase 2 — Core finance
- User authentication and session/token strategy.
- Accounts, categories, transactions, income/expense classification.
- Atomic linked transfers and account balance calculations.
- Search, filters, pagination, dashboard summaries.

## Phase 3 — Reduce manual entry
- CSV import with preview, validation, duplicate detection, and reconciliation.
- Provider adapter interface and consent lifecycle.
- Scheduled sync jobs with retries, audit logs, and revocation.
- Optional notification workflow for sync failures.

## Phase 4 — Migration
- V1 export command and v2 import command.
- Idempotent migration batches and dry-run reports.
- Balance reconciliation and bike-trip/document migration.
- Cutover checklist with rollback plan.

## Phase 5 — Production readiness
- Role-based authorization, rate limits, audit logs, backups, monitoring.
- Database ownership enforcement and migrations policy.
- Security review, load tests, deployment automation.
