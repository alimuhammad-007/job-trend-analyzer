"""
backend/tests/test_api.py
==========================
Integration tests for all major API endpoints.

Uses pytest + httpx AsyncClient against a real in-memory SQLite DB.
Each test is isolated — the DB is created fresh and torn down per session.

Run with:
    cd backend
    pytest tests/ -v --asyncio-mode=auto
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.main import app
from app.db.database import get_db, Base


# ── In-memory SQLite for tests ────────────────────────────────────────────

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    """Create all tables once for the test session."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    """HTTP client with the test DB injected."""
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()


# ── Health ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data


# ── Dashboard ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_dashboard_stats_empty(client: AsyncClient):
    """Dashboard should return zeros on an empty database."""
    resp = await client.get("/api/v1/dashboard")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_jobs"] == 0
    assert data["total_companies"] == 0
    assert data["remote_pct"] == 0
    assert isinstance(data["top_skills"], list)
    assert isinstance(data["top_companies"], list)


# ── Jobs ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_jobs_empty(client: AsyncClient):
    resp = await client.get("/api/v1/jobs")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []
    assert data["page"] == 1


@pytest.mark.asyncio
async def test_list_jobs_pagination_params(client: AsyncClient):
    resp = await client.get("/api/v1/jobs?page=1&page_size=10")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_list_jobs_invalid_page(client: AsyncClient):
    resp = await client.get("/api/v1/jobs?page=0")
    assert resp.status_code == 422   # Pydantic validation error


@pytest.mark.asyncio
async def test_job_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/jobs/99999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_jobs_filter_params(client: AsyncClient):
    """All filter combinations should return 200 even with empty DB."""
    params_list = [
        {"country": "us"},
        {"is_remote": "true"},
        {"employment_type": "full-time"},
        {"salary_min": "50000"},
        {"source": "remoteok"},
        {"search": "python"},
        {"skill": "sql"},
        {"sort_by": "salary_min", "sort_order": "desc"},
    ]
    for params in params_list:
        resp = await client.get("/api/v1/jobs", params=params)
        assert resp.status_code == 200, f"Failed with params {params}: {resp.text}"


# ── Skills ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_skills_empty(client: AsyncClient):
    resp = await client.get("/api/v1/skills")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_top_skills(client: AsyncClient):
    resp = await client.get("/api/v1/skills/top?limit=5")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_skills_by_category(client: AsyncClient):
    resp = await client.get("/api/v1/skills/by-category")
    assert resp.status_code == 200
    assert isinstance(resp.json(), dict)


# ── Salary ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_salary_by_skill(client: AsyncClient):
    resp = await client.get("/api/v1/salary/by-skill")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_salary_by_country(client: AsyncClient):
    resp = await client.get("/api/v1/salary/by-country")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_salary_distribution(client: AsyncClient):
    resp = await client.get("/api/v1/salary/distribution")
    assert resp.status_code == 200
    data = resp.json()
    assert "buckets" in data
    assert "counts" in data
    assert len(data["buckets"]) == len(data["counts"])


# ── Companies ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_companies(client: AsyncClient):
    resp = await client.get("/api/v1/companies")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Geographic ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_country_stats(client: AsyncClient):
    resp = await client.get("/api/v1/geographic/countries")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_remote_vs_onsite(client: AsyncClient):
    resp = await client.get("/api/v1/geographic/remote-vs-onsite")
    assert resp.status_code == 200
    data = resp.json()
    assert "remote" in data
    assert "onsite" in data
    assert "remote_pct" in data
    assert data["remote"] + data["onsite"] == data["total"]


# ── Trends ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_skill_trend_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/trends/skill/nonexistent-skill-xyz")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_trend_compare(client: AsyncClient):
    resp = await client.get("/api/v1/trends/compare?skills=python,sql")
    assert resp.status_code == 200
    assert isinstance(resp.json(), dict)


# ── Forecast ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_forecast_unknown_skill(client: AsyncClient):
    """Should return empty forecast gracefully, not 500."""
    resp = await client.get("/api/v1/forecast/skill/nonexistent-skill-xyz")
    assert resp.status_code == 200
    data = resp.json()
    assert data["historical"] == []
    assert data["forecast"] == []


# ── AI Advisor ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_advisor_basic(client: AsyncClient):
    resp = await client.post(
        "/api/v1/advisor/advice",
        json={"current_skills": ["python", "sql"], "target_role": "data analyst"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "summary" in data
    assert "skill_gaps" in data
    assert "recommended_path" in data
    assert isinstance(data["recommended_path"], list)


@pytest.mark.asyncio
async def test_advisor_empty_skills_rejected(client: AsyncClient):
    """Empty current_skills should fail Pydantic validation."""
    resp = await client.post(
        "/api/v1/advisor/advice",
        json={"current_skills": []},
    )
    assert resp.status_code == 422


# ── Collector ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_collection_status(client: AsyncClient):
    resp = await client.get("/api/v1/collector/status")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_jobs" in data


@pytest.mark.asyncio
async def test_trigger_collection_starts(client: AsyncClient):
    """Trigger endpoint should accept the request and return 200."""
    resp = await client.post("/api/v1/collector/run")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "running"


# ── Reports ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_reports(client: AsyncClient):
    resp = await client.get("/api/v1/reports")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── OpenAPI ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_openapi_schema_generated(client: AsyncClient):
    """Ensure the OpenAPI schema is accessible — important for frontend clients."""
    resp = await client.get("/openapi.json")
    assert resp.status_code == 200
    schema = resp.json()
    assert schema["info"]["title"] == "Job Trend Analyzer"
    assert "/api/v1/jobs" in schema["paths"]
    assert "/api/v1/dashboard" in schema["paths"]
