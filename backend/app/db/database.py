"""
backend/app/db/database.py
==========================
Async SQLAlchemy engine, session factory, and dependency injection helper.

Design decisions:
  - AsyncSession throughout — no blocking DB calls in the async FastAPI process
  - Single engine, shared across the app lifetime
  - PostgreSQL for production, SQLite+aiosqlite for local/free-tier deployments
  - `get_db()` is the FastAPI dependency used in every endpoint
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


# ── Base class for all ORM models ─────────────────────────────────────────

class Base(DeclarativeBase):
    """
    Shared declarative base.
    All SQLAlchemy models in app/models/ inherit from this.
    """
    pass


# ── Engine factory ────────────────────────────────────────────────────────

def _build_engine():
    db_url = settings.effective_database_url

    if db_url.startswith("sqlite"):
        logger.info("Using SQLite database: %s", db_url)
        # SQLite needs special pooling for async + concurrency
        return create_async_engine(
            db_url,
            echo=settings.DEBUG,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

    logger.info("Using PostgreSQL database")
    return create_async_engine(
        db_url,
        echo=settings.DEBUG,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,     # Reconnect on stale connections
    )


engine = _build_engine()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,     # Keep objects usable after commit
    autoflush=False,
)


# ── FastAPI dependency ────────────────────────────────────────────────────

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Yield an async DB session per request, always closing it afterwards.

    Usage in endpoints:
        @router.get("/jobs")
        async def list_jobs(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ── Table creation (used in startup) ─────────────────────────────────────

async def create_tables() -> None:
    """Create all tables defined in ORM models. Safe to call on every startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables initialized.")


async def drop_tables() -> None:
    """Drop all tables — only used in tests."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
