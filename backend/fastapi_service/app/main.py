from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Expenses Platform API",
    version="1.0.0",
    description="Transaction, transfer, analytics, and integration API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "fastapi"}

@app.get("/api/v1", tags=["system"])
async def api_root() -> dict[str, str]:
    return {"name": "Expenses Platform API", "version": "v1"}
