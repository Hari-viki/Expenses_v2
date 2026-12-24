# FastAPI endpoints

Base URL: http://localhost:8001

- GET /health — health check.
- POST /api/v1/auth/login — authenticate existing Django credentials and issue a short-lived bearer token.
- GET /api/v1/auth/me — current user.
- GET, POST /api/v1/banks — list/create bank master names.
- GET, POST /api/v1/expenses — list/create income or expense entries.
- POST /api/v1/transfers — atomic paired bank transfer.
- GET /api/v1/dashboard — bank balances, dashboard totals and recent entries.
- GET, POST /api/v1/bike/trips — bike trip records.
- GET /api/v1/reports/expenses — filtered expense report data.

Protected endpoints require Authorization: Bearer <access_token>. Interactive API docs are available at /docs.
