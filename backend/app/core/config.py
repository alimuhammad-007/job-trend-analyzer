"""
backend/app/core/config.py
==========================
Centralized settings loaded from environment variables via pydantic-settings.
Import `settings` anywhere in the app — never read os.environ directly.

Environment file priority:
  1. Shell environment variables (highest)
  2. .env file in the backend directory
  3. Default values defined here (lowest)
"""

from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────────────────
    APP_NAME: str = "Job Trend Analyzer"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"          # development | staging | production
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # ── API ───────────────────────────────────────────────────────────────
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7   # 7 days

    # ── CORS ─────────────────────────────────────────────────────────────
    # In production, replace with your actual Vercel domain
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5173",       # Vite dev server
        "http://localhost:3000",
        "https://your-app.vercel.app", # Replace with real domain
    ]

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # ── Database ──────────────────────────────────────────────────────────
    # Set DATABASE_URL in .env to use PostgreSQL in production:
    #   DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/jobtrends
    # Leave unset to auto-use SQLite (great for local dev & free-tier hosting)
    DATABASE_URL: Optional[str] = None
    SQLITE_PATH: str = "./data/jobs.db"

    @property
    def effective_database_url(self) -> str:
        """Return PostgreSQL URL if set, otherwise SQLite."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"sqlite+aiosqlite:///{self.SQLITE_PATH}"

    # ── Job APIs ─────────────────────────────────────────────────────────
    ADZUNA_APP_ID: str = ""
    ADZUNA_API_KEY: str = ""
    JSEARCH_API_KEY: str = ""

    # ── Collection settings ───────────────────────────────────────────────
    MAX_JOBS_PER_QUERY: int = 50
    COLLECTION_SCHEDULE_HOUR: int = 2        # Run at 2 AM daily
    SEARCH_QUERIES: List[str] = [
        "data analyst",
        "data scientist",
        "machine learning engineer",
        "AI engineer",
        "data engineer",
    ]

    # ── AI / LLM — Groq ──────────────────────────────────────────────────
    # Used by the Career Advisor agent for fast, free LLM summaries.
    # Get a free key at https://console.groq.com/keys
    GROQ_API_KEY: str = ""
    # Recommended model — fast and capable on Groq's free tier:
    #   llama-3.3-70b-versatile   (default, best quality)
    #   llama-3.1-8b-instant      (fastest, lower cost)
    #   mixtral-8x7b-32768        (large context window)
    GROQ_MODEL: str = "llama-3.3-70b-versatile"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — call this everywhere."""
    return Settings()


# Module-level alias for convenience
settings = get_settings()
