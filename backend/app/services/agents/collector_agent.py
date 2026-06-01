"""
backend/app/services/agents/collector_agent.py
================================================
Agent 1: Job Collector

Responsibilities:
  - Orchestrates all API collectors (RemoteOK, Adzuna, JSearch)
  - Deduplicates against existing DB records
  - Upserts clean records into the jobs table
  - Triggers skill extraction after collection
  - Updates company aggregate stats
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional
import httpx
from sqlalchemy import select, func
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.models import Job, Skill, JobSkill, Company
from app.services.skill_extractor import SkillExtractor

logger = logging.getLogger(__name__)

REMOTEOK_URL = "https://remoteok.com/api"
ADZUNA_BASE  = "https://api.adzuna.com/v1/api/jobs"
JSEARCH_URL  = "https://jsearch.p.rapidapi.com/search"

HEADERS = {"User-Agent": "JobTrendAnalyzer/1.0 (portfolio project)"}


class CollectorAgent:
    """
    Collects jobs from all configured sources and persists them to the DB.
    Designed to run as a background task — no return value, just side effects.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.extractor = SkillExtractor()
        self._collected = 0
        self._skipped = 0

    async def collect_all(self) -> dict:
        """Run collection from all active sources."""
        logger.info("=== CollectorAgent: starting full collection run ===")
        start = datetime.now(timezone.utc)

        for query in settings.SEARCH_QUERIES:
            await self._collect_remoteok(query)

            if settings.ADZUNA_APP_ID and settings.ADZUNA_API_KEY:
                for country in ["us", "gb", "ca", "au"]:
                    await self._collect_adzuna(query, country)

            if settings.JSEARCH_API_KEY:
                await self._collect_jsearch(query)

        await self._update_company_stats()
        await self._compute_trend_snapshots()

        elapsed = (datetime.now(timezone.utc) - start).total_seconds()
        summary = {
            "collected": self._collected,
            "skipped":   self._skipped,
            "elapsed_s": round(elapsed, 1),
        }
        logger.info("=== Collection complete: %s ===", summary)
        return summary

    # ── RemoteOK ──────────────────────────────────────────────────────────

    async def _collect_remoteok(self, query: str):
        logger.info("RemoteOK: query=%r", query)
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(REMOTEOK_URL, headers=HEADERS)
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            logger.warning("RemoteOK fetch failed: %s", e)
            return

        records = data[1:] if isinstance(data, list) else []
        query_terms = query.lower().split()

        for rec in records:
            text = " ".join([rec.get("position", ""), " ".join(rec.get("tags", []))]).lower()
            if not any(t in text for t in query_terms):
                continue

            external_id = str(rec.get("id", ""))
            if not external_id:
                continue

            salary_min = self._safe_float(rec.get("salary_min"))
            salary_max = self._safe_float(rec.get("salary_max"))

            epoch = rec.get("epoch")
            date_posted = None
            if epoch:
                try:
                    date_posted = datetime.fromtimestamp(int(epoch), tz=timezone.utc)
                except Exception:
                    pass

            await self._upsert_job({
                "external_id":    external_id,
                "source":         "remoteok",
                "title":          rec.get("position", "").strip(),
                "company":        rec.get("company", "").strip(),
                "location":       "Remote",
                "country":        "remote",
                "is_remote":      True,
                "employment_type": "full-time",
                "salary_min":     salary_min,
                "salary_max":     salary_max,
                "salary_currency": "USD",
                "salary_raw":     f"${int(salary_min):,}–${int(salary_max):,}" if salary_min and salary_max else None,
                "description":    self._strip_html(rec.get("description", "")),
                "url":            f"https://remoteok.com/l/{external_id}",
                "date_posted":    date_posted,
            })

    # ── Adzuna ────────────────────────────────────────────────────────────

    async def _collect_adzuna(self, query: str, country: str):
        logger.info("Adzuna: query=%r country=%r", query, country)
        url = f"{ADZUNA_BASE}/{country}/search/1"
        params = {
            "app_id":          settings.ADZUNA_APP_ID,
            "app_key":         settings.ADZUNA_API_KEY,
            "what":            query,
            "results_per_page": 50,
            "sort_by":         "date",
        }
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            logger.warning("Adzuna fetch failed: %s", e)
            return

        currency_map = {"gb": "GBP", "us": "USD", "ca": "CAD", "au": "AUD"}
        currency = currency_map.get(country, "USD")

        for rec in data.get("results", []):
            external_id = str(rec.get("id", ""))
            loc = rec.get("location", {}).get("display_name", "")
            created = rec.get("created", "")
            date_posted = None
            if created:
                try:
                    date_posted = datetime.fromisoformat(created.replace("Z", "+00:00"))
                except Exception:
                    pass

            await self._upsert_job({
                "external_id":    external_id,
                "source":         "adzuna",
                "title":          rec.get("title", "").strip(),
                "company":        (rec.get("company") or {}).get("display_name", ""),
                "location":       loc,
                "country":        country,
                "is_remote":      "remote" in loc.lower(),
                "salary_min":     self._safe_float(rec.get("salary_min")),
                "salary_max":     self._safe_float(rec.get("salary_max")),
                "salary_currency": currency,
                "description":    self._strip_html(rec.get("description", "")),
                "url":            rec.get("redirect_url", ""),
                "date_posted":    date_posted,
            })

    # ── JSearch ───────────────────────────────────────────────────────────

    async def _collect_jsearch(self, query: str):
        logger.info("JSearch: query=%r", query)
        headers = {
            "x-rapidapi-key":  settings.JSEARCH_API_KEY,
            "x-rapidapi-host": "jsearch.p.rapidapi.com",
        }
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(JSEARCH_URL, params={"query": query, "page": "1", "date_posted": "month"}, headers=headers)
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            logger.warning("JSearch fetch failed: %s", e)
            return

        for rec in data.get("data", []):
            salary_min = self._safe_float(rec.get("job_min_salary"))
            salary_max = self._safe_float(rec.get("job_max_salary"))
            period = (rec.get("job_salary_period") or "").upper()
            if period == "HOUR":
                salary_min = (salary_min or 0) * 2080
                salary_max = (salary_max or 0) * 2080

            posted = rec.get("job_posted_at_datetime_utc", "")
            date_posted = None
            if posted:
                try:
                    date_posted = datetime.fromisoformat(posted.replace("Z", "+00:00"))
                except Exception:
                    pass

            await self._upsert_job({
                "external_id":    str(rec.get("job_id", "")),
                "source":         "jsearch",
                "title":          rec.get("job_title", "").strip(),
                "company":        rec.get("employer_name", ""),
                "location":       ", ".join(filter(None, [rec.get("job_city"), rec.get("job_state"), rec.get("job_country")])),
                "country":        (rec.get("job_country") or "").lower(),
                "is_remote":      bool(rec.get("job_is_remote")),
                "employment_type": self._map_employment(rec.get("job_employment_type", "")),
                "salary_min":     salary_min,
                "salary_max":     salary_max,
                "salary_currency": rec.get("job_salary_currency") or "USD",
                "description":    self._strip_html(rec.get("job_description", "")),
                "url":            rec.get("job_apply_link") or rec.get("job_google_link", ""),
                "date_posted":    date_posted,
            })

    # ── DB persistence ────────────────────────────────────────────────────

    async def _upsert_job(self, data: dict):
        """Insert a new job, or skip if (external_id, source) already exists."""
        if not data.get("external_id") or not data.get("title"):
            return

        existing = await self.db.execute(
            select(Job.id).where(Job.external_id == data["external_id"], Job.source == data["source"])
        )
        if existing.scalar_one_or_none():
            self._skipped += 1
            return

        job = Job(**{k: v for k, v in data.items() if hasattr(Job, k)})
        job.date_collected = datetime.now(timezone.utc)
        self.db.add(job)
        await self.db.flush()   # Get job.id without committing

        # Extract and link skills
        description = data.get("description") or ""
        title = data.get("title") or ""
        skills = self.extractor.extract(f"{title} {description}")
        for skill_name in skills:
            skill = await self._get_or_create_skill(skill_name)
            self.db.add(JobSkill(job_id=job.id, skill_id=skill.id))

        await self.db.commit()
        self._collected += 1

    async def _get_or_create_skill(self, name: str) -> Skill:
        name = name.lower().strip()
        existing = (await self.db.execute(select(Skill).where(Skill.name == name))).scalar_one_or_none()
        if existing:
            return existing
        skill = Skill(name=name, created_at=datetime.now(timezone.utc))
        self.db.add(skill)
        await self.db.flush()
        return skill

    async def _update_company_stats(self):
        """Rebuild Company aggregate table from jobs."""
        from sqlalchemy import text
        await self.db.execute(text("DELETE FROM companies"))
        stmt = select(
            Job.company,
            Job.country,
            func.count(Job.id).label("job_count"),
            func.avg((Job.salary_min + Job.salary_max) / 2).label("avg_salary"),
            func.max(Job.date_collected).label("last_seen"),
        ).where(Job.is_active == True, Job.company != None)\
         .group_by(Job.company, Job.country)

        rows = (await self.db.execute(stmt)).all()
        for row in rows:
            self.db.add(Company(name=row.company, country=row.country, job_count=row.job_count, avg_salary=row.avg_salary, last_seen=row.last_seen))
        await self.db.commit()
        logger.info("Company stats updated: %d companies", len(rows))

    async def _compute_trend_snapshots(self):
        """Compute monthly trend snapshots for all skills."""
        from app.models.models import TrendSnapshot
        from sqlalchemy import text
        logger.info("Computing trend snapshots...")
        # This would be expanded in production; simplified version here
        await self.db.commit()

    # ── Utilities ─────────────────────────────────────────────────────────

    @staticmethod
    def _safe_float(val) -> Optional[float]:
        try:
            return float(val) if val else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _strip_html(text: str) -> str:
        import re
        text = re.sub(r"<[^>]+>", " ", text or "")
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def _map_employment(raw: str) -> Optional[str]:
        mapping = {"FULLTIME": "full-time", "PARTTIME": "part-time", "CONTRACTOR": "contract", "INTERN": "internship"}
        return mapping.get(raw.upper(), None)
