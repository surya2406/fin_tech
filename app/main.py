"""Application entrypoint for the finance dashboard backend."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth_api import router as auth_router
from app.api.dashboard_api import router as dashboard_router
from app.api.record_api import router as record_router
from app.api.user_api import router as user_router
from app.core.config import APP_NAME, APP_VERSION
from app.db.database import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database schema and seed data during app startup."""
    await init_db()
    yield


app = FastAPI(title=APP_NAME, version=APP_VERSION, lifespan=lifespan)


app.include_router(auth_router)
app.include_router(user_router, prefix="/users", tags=["Users"])
app.include_router(record_router, prefix="/records", tags=["Records"])
app.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Return a lightweight health response for uptime checks."""
    return {"status": "ok"}
