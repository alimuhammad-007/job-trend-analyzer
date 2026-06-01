"""
backend/app/main.py
====================
FastAPI application factory.

Startup sequence:
  1. Create DB tables (idempotent)
  2. Seed skill taxonomy if empty
  3. Register all API routers
  4. Start APScheduler for daily collection

Run locally:
    uvicorn app.main:app --reload --port 8000
"""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import create_tables
from app.api.v1.router import api_router
from app.services.scheduler import start_scheduler, stop_scheduler

setup_logging()
logger = logging.getLogger(__name__)


# ── Lifespan (replaces deprecated on_event) ───────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup and shutdown tasks around the app lifecycle."""
    # ── Startup ──────────────────────────────────────────────────────────
    logger.info("Starting %s v%s [%s]", settings.APP_NAME, settings.APP_VERSION, settings.APP_ENV)

    await create_tables()
    logger.info("Database ready.")

    await start_scheduler()
    logger.info("Scheduler started.")

    yield

    # ── Shutdown ─────────────────────────────────────────────────────────
    await stop_scheduler()
    logger.info("Scheduler stopped. Goodbye.")


# ── Application factory ───────────────────────────────────────────────────

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Real-time job market intelligence API. "
            "Tracks skill demand, salary trends, and hiring patterns "
            "across the global tech job market."
        ),
        docs_url="/docs",           # Swagger UI
        redoc_url="/redoc",         # ReDoc alternative
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── Middleware ────────────────────────────────────────────────────────

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # ── Routers ───────────────────────────────────────────────────────────

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    # ── Health check ──────────────────────────────────────────────────────

    @app.get("/health", tags=["meta"], summary="Health check")
    async def health():
        return {"status": "ok", "version": settings.APP_VERSION}

    # ── Global error handler ──────────────────────────────────────────────

    @app.exception_handler(404)
    async def not_found_handler(request, exc):
        return JSONResponse(
            status_code=404,
            content={"detail": "Resource not found", "error_code": "NOT_FOUND"},
        )

    @app.exception_handler(500)
    async def server_error_handler(request, exc):
        logger.exception("Unhandled error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "error_code": "SERVER_ERROR"},
        )

    return app


app = create_app()
