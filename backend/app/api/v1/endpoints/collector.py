import logging
import re
from datetime import datetime, timezone
from typing import Optional
import httpx
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.models.models import Job, Skill, JobSkill, Company, TrendSnapshot
from app.services.skill_extractor import SkillExtractor
from fastapi import APIRouter, Depends
from app.db.database import get_db

router = APIRouter()

logger = logging.getLogger(__name__)

REMOTEOK_URL = "https://remoteok.com/api"
ADZUNA_BASE  = "https://api.adzuna.com/v1/api/jobs"
JSEARCH_URL  = "https://jsearch.p.rapidapi.com/search"
HEADERS = {"User-Agent": "JobTrendAnalyzer/1.0 (portfolio project)"}

def _is_sqlite(db: AsyncSession) -> bool:
    return db.bind.dialect.name == "sqlite"

async def _upsert_job_row(db: AsyncSession, values: dict) -> Optional[int]:
    if _is_sqlite(db):
        from sqlalchemy.dialects.sqlite import insert as sqlite_insert
        stmt = sqlite_insert(Job).values(**values).on_conflict_do_nothing(index_elements=["external_id", "source"]).returning(Job.id)
    else:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        stmt = pg_insert(Job).values(**values).on_conflict_do_nothing(index_elements=["external_id", "source"]).returning(Job.id)
    result = await db.execute(stmt)
    new_id = result.scalar_one_or_none()
    if new_id is not None: return new_id
    existing = await db.execute(select(Job.id).where(Job.external_id == values["external_id"], Job.source == values["source"]))
    return existing.scalar_one_or_none()

async def _upsert_skill_row(db: AsyncSession, name: str, category: str) -> Optional[int]:
    if _is_sqlite(db):
        from sqlalchemy.dialects.sqlite import insert as sqlite_insert
        stmt = sqlite_insert(Skill).values(name=name, category=category, created_at=datetime.now(timezone.utc)).on_conflict_do_nothing(index_elements=["name"]).returning(Skill.id)
    else:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        stmt = pg_insert(Skill).values(name=name, category=category, created_at=datetime.now(timezone.utc)).on_conflict_do_nothing(index_elements=["name"]).returning(Skill.id)
    result = await db.execute(stmt)
    new_id = result.scalar_one_or_none()
    if new_id is not None: return new_id
    existing = await db.execute(select(Skill.id).where(Skill.name == name))
    return existing.scalar_one_or_none()

async def _upsert_job_skill_row(db: AsyncSession, job_id: int, skill_id: int) -> None:
    if _is_sqlite(db):
        from sqlalchemy.dialects.sqlite import insert as sqlite_insert
        stmt = sqlite_insert(JobSkill).values(job_id=job_id, skill_id=skill_id, frequency=1).on_conflict_do_nothing()
    else:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        stmt = pg_insert(JobSkill).values(job_id=job_id, skill_id=skill_id, frequency=1).on_conflict_do_nothing()
    await db.execute(stmt)

class CollectorAgent:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.extractor = SkillExtractor()
        self._inserted = 0
        self._skipped = 0
        self._skills_linked = 0

    async def collect_all(self) -> dict:
        logger.info("=== Starting collection run ===")
        for query in settings.SEARCH_QUERIES:
            await self._collect_remoteok(query)
            # Add other collectors here as needed
        await self._update_company_stats()
        await self._compute_trend_snapshots()
        return {"inserted": self._inserted, "skipped": self._skipped, "skills_linked": self._skills_linked}

    async def _collect_remoteok(self, query: str) -> None:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(REMOTEOK_URL, headers=HEADERS)
                data = resp.json()
            for rec in data[1:]:
                await self._upsert_job({
                    "external_id": str(rec.get("id")),
                    "source": "remoteok",
                    "title": rec.get("position"),
                    "description": self._strip_html(rec.get("description", "")),
                    "date_collected": datetime.now(timezone.utc)
                })
        except Exception as e:
            logger.error(f"RemoteOK error: {e}")

    async def _upsert_job(self, data: dict) -> None:
        try:
            job_id = await _upsert_job_row(self.db, data)
            await self.db.commit()
            if job_id:
                await self._process_skills(job_id, data["title"], data["description"])
                self._inserted += 1
        except Exception as e:
            await self.db.rollback()

    async def _process_skills(self, job_id: int, title: str, description: str) -> None:
        skills = self.extractor.extract(f"{title} {description}")
        for name in skills:
            skill_id = await _upsert_skill_row(self.db, name, self.extractor.categorize(name))
            if skill_id:
                await _upsert_job_skill_row(self.db, job_id, skill_id)
        await self.db.commit()

    async def _update_company_stats(self) -> None:
        # Implementation for company aggregation
        pass

    async def _compute_trend_snapshots(self) -> None:
        # Implementation for trend calculations
        pass

    @staticmethod
    def _strip_html(raw: str) -> str:
        return re.sub(r"<[^>]+>", " ", raw or "").strip()
    
@router.post("/run")
async def run_collector_endpoint(db: AsyncSession = Depends(get_db)):
    """
    Manually trigger the data collection process.
    Matches path: /api/v1/collector/run
    """
    agent = CollectorAgent(db)
    result = await agent.collect_all()
    return {"status": "success", "summary": result}