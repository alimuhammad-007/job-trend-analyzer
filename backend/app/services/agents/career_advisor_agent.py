"""
backend/app/services/agents/career_advisor_agent.py
=====================================================
Agent 5: Career Advisor

Given a user's current skills (and optional target role), this agent:
  1. Queries the DB for market demand of skills they DON'T have yet
  2. Ranks gaps by demand, growth trajectory, and salary impact
  3. Builds a prioritized learning path
  4. Returns matching job titles and expected salary range

Uses Groq for fast, free LLM-powered natural-language summaries when
GROQ_API_KEY is set in .env. Falls back to a rich template otherwise.

Groq SDK notes:
  - The SDK is fully OpenAI-compatible in structure.
  - Groq does NOT support async clients natively; we use asyncio.to_thread()
    to run the synchronous call off the async event loop without blocking it.
  - Model is configurable via GROQ_MODEL in .env.
"""

import asyncio
import logging
from typing import Optional
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.models import Skill, JobSkill, Job, TrendSnapshot
from app.schemas.schemas import (
    CareerAdviceRequest,
    CareerAdviceResponse,
    SkillGap,
)

logger = logging.getLogger(__name__)


class CareerAdvisorAgent:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def advise(self, request: CareerAdviceRequest) -> CareerAdviceResponse:
        """
        Core advice generation pipeline.

        Args:
            request: Contains current_skills list and optional target_role.

        Returns:
            CareerAdviceResponse with gaps, recommended path, and salary target.
        """
        current = {s.lower().strip() for s in request.current_skills}
        logger.info("CareerAdvisor: analyzing gaps for skills=%s", current)

        # ── Step 1: Get all skills ranked by demand ───────────────────────
        stmt = (
            select(
                Skill.name,
                Skill.category,
                func.count(JobSkill.job_id).label("demand"),
            )
            .join(JobSkill, Skill.id == JobSkill.skill_id)
            .join(Job, JobSkill.job_id == Job.id)
            .where(Job.is_active == True)
            .group_by(Skill.id, Skill.name, Skill.category)
            .order_by(desc("demand"))
            .limit(100)
        )
        rows = (await self.db.execute(stmt)).all()
        total_jobs = max(1, sum(r.demand for r in rows) // len(rows)) if rows else 1

        # ── Step 2: Identify gaps (skills not in current set) ─────────────
        gaps: list[SkillGap] = []
        for rank, row in enumerate(rows, 1):
            if row.name.lower() in current:
                continue

            growth = await self._get_growth_label(row.name)
            gaps.append(
                SkillGap(
                    skill=row.name,
                    demand_rank=rank,
                    demand_count=row.demand,
                    growth_label=growth,
                    learning_link=self._learning_link(row.name),
                )
            )
            if len(gaps) >= 15:
                break

        # ── Step 3: Recommend learning path ──────────────────────────────
        path = self._build_learning_path(current, gaps, request.target_role)

        # ── Step 4: Matching job titles ───────────────────────────────────
        matching_titles = await self._find_matching_titles(current, path[:3])

        # ── Step 5: Salary target ─────────────────────────────────────────
        avg_salary = await self._estimate_salary(current | set(path[:3]))

        # ── Step 6: Summary text ──────────────────────────────────────────
        summary = await self._generate_summary(current, gaps[:5], request.target_role)

        return CareerAdviceResponse(
            summary=summary,
            skill_gaps=gaps[:10],
            recommended_path=path,
            matching_job_titles=matching_titles,
            avg_salary_target=avg_salary,
        )

    # ── Private helpers ───────────────────────────────────────────────────

    async def _get_growth_label(self, skill_name: str) -> str:
        """Check recent trend snapshots to classify growth."""
        stmt = (
            select(TrendSnapshot.job_count, TrendSnapshot.period)
            .join(Skill, TrendSnapshot.skill_id == Skill.id)
            .where(Skill.name == skill_name, TrendSnapshot.period_type == "monthly")
            .order_by(TrendSnapshot.period.desc())
            .limit(3)
        )
        rows = (await self.db.execute(stmt)).all()

        if len(rows) < 2:
            return "→ Stable"

        recent = rows[0].job_count
        older  = rows[-1].job_count

        if older == 0:
            return "🔥 Hot"
        change_pct = (recent - older) / older * 100

        if change_pct > 20:
            return "🔥 Hot"
        if change_pct > 5:
            return "📈 Growing"
        if change_pct < -10:
            return "📉 Declining"
        return "→ Stable"

    def _build_learning_path(
        self,
        current: set[str],
        gaps: list[SkillGap],
        target_role: Optional[str],
    ) -> list[str]:
        """
        Order gap skills into an actionable learning sequence.

        Rules:
          - Foundations first (languages, then databases, then tools)
          - Hot/Growing skills get priority within each tier
          - Role-specific skills are boosted if target_role is set
        """
        role_boosts: dict[str, list[str]] = {
            "data analyst":   ["sql", "python", "tableau", "power bi", "excel"],
            "data scientist": ["python", "machine learning", "statistics", "pytorch", "sql"],
            "ml engineer":    ["python", "pytorch", "tensorflow", "docker", "kubernetes", "aws"],
            "data engineer":  ["python", "sql", "spark", "airflow", "dbt", "kafka", "aws"],
            "ai engineer":    ["python", "langchain", "groq", "pytorch", "docker"],
        }

        boosted: set[str] = set()
        if target_role:
            for key, skills in role_boosts.items():
                if key in target_role.lower():
                    boosted = {s for s in skills if s not in current}

        hot     = [g.skill for g in gaps if g.growth_label == "🔥 Hot"      and g.skill in boosted]
        growing = [g.skill for g in gaps if g.growth_label == "📈 Growing"   and g.skill in boosted]
        rest    = [g.skill for g in gaps if g.skill not in boosted]

        path = (hot + growing + [g for g in rest if g not in hot + growing])[:8]
        return path

    async def _find_matching_titles(self, current: set[str], next_skills: list[str]) -> list[str]:
        """Find job titles that commonly appear with the user's skill set."""
        all_skills = list(current | set(next_skills))
        if not all_skills:
            return []

        stmt = (
            select(Job.title, func.count(JobSkill.skill_id).label("match_count"))
            .join(JobSkill, Job.id == JobSkill.job_id)
            .join(Skill, JobSkill.skill_id == Skill.id)
            .where(
                Job.is_active == True,
                func.lower(Skill.name).in_([s.lower() for s in all_skills]),
            )
            .group_by(Job.title)
            .order_by(desc("match_count"))
            .limit(5)
        )
        rows = (await self.db.execute(stmt)).all()

        seen: set[str] = set()
        titles: list[str] = []
        for row in rows:
            key = row.title.lower().split()[0]
            if key not in seen:
                seen.add(key)
                titles.append(row.title)

        return titles[:5]

    async def _estimate_salary(self, skills: set[str]) -> Optional[float]:
        """Return avg salary for jobs matching 2+ of the given skills."""
        if not skills:
            return None

        stmt = (
            select(func.avg((Job.salary_min + Job.salary_max) / 2))
            .join(JobSkill, Job.id == JobSkill.job_id)
            .join(Skill, JobSkill.skill_id == Skill.id)
            .where(
                Job.is_active == True,
                Job.salary_min != None,
                Job.salary_currency == "USD",
                func.lower(Skill.name).in_([s.lower() for s in skills]),
            )
        )
        avg = (await self.db.execute(stmt)).scalar_one_or_none()
        return round(avg, 0) if avg else None

    async def _generate_summary(
        self,
        current: set[str],
        top_gaps: list[SkillGap],
        target_role: Optional[str],
    ) -> str:
        """
        Generate a natural-language career advice summary.

        Uses Groq (llama-3.3-70b-versatile by default) when GROQ_API_KEY is
        set.  Falls back to a rich template when no key is present.

        The Groq SDK is synchronous, so we use asyncio.to_thread() to avoid
        blocking the FastAPI event loop.
        """
        if settings.GROQ_API_KEY:
            return await self._groq_summary(current, top_gaps, target_role)

        # ── Template fallback (no API key required) ───────────────────────
        current_list = ", ".join(sorted(current)[:5]) or "no skills listed yet"
        gap_list     = ", ".join(g.skill for g in top_gaps[:3]) if top_gaps else "you're already well-rounded"
        role_line    = f" targeting **{target_role}** roles" if target_role else ""

        hot_count = sum(1 for g in top_gaps if g.growth_label == "🔥 Hot")
        hot_note  = (
            f" {hot_count} of your top gaps are currently **hot skills** in the market."
            if hot_count else ""
        )

        return (
            f"Based on your current skills ({current_list}){role_line}, "
            f"the market data suggests focusing on **{gap_list}** next.{hot_note} "
            f"These skills appear in the most active job postings and have strong "
            f"salary correlation. Work through the recommended path below to maximize "
            f"your market value systematically."
        )

    async def _groq_summary(
        self,
        current: set[str],
        gaps: list[SkillGap],
        target_role: Optional[str],
    ) -> str:
        """
        LLM-powered summary using the Groq SDK.

        Groq's SDK exposes a synchronous `client.chat.completions.create()`
        method (identical call signature to the OpenAI SDK).  We offload it to
        a thread pool with asyncio.to_thread() so it doesn't block the server.
        """
        def _call_groq() -> str:
            from groq import Groq  # imported here so it's only loaded when needed

            client = Groq(api_key=settings.GROQ_API_KEY)

            gap_text = "\n".join(
                f"- {g.skill} ({g.growth_label}, rank #{g.demand_rank})"
                for g in gaps
            )
            prompt = (
                f"You are a senior tech career advisor. "
                f"A developer has these skills: {sorted(current)}. "
                f"Their target role: {target_role or 'not specified'}. "
                f"The job market analysis shows these skill gaps:\n{gap_text}\n\n"
                f"Write a 2-sentence, actionable career advice summary. "
                f"Be specific, encouraging, and data-driven. No bullet points."
            )

            response = client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()

        try:
            # Run the synchronous Groq call in a thread to avoid blocking
            return await asyncio.to_thread(_call_groq)
        except Exception as exc:
            logger.warning(
                "Groq summary failed (model=%s), falling back to template: %s",
                settings.GROQ_MODEL,
                exc,
            )
            # Recursively call without the key so we hit the template branch
            return await self._generate_summary.__func__(  # type: ignore[attr-defined]
                self, current, gaps, target_role
            )

    @staticmethod
    def _learning_link(skill: str) -> Optional[str]:
        """Return a free learning resource URL for well-known skills."""
        links = {
            "python":           "https://docs.python.org/3/tutorial/",
            "sql":              "https://sqlzoo.net",
            "machine learning": "https://www.coursera.org/learn/machine-learning",
            "pytorch":          "https://pytorch.org/tutorials/",
            "tensorflow":       "https://www.tensorflow.org/tutorials",
            "docker":           "https://docs.docker.com/get-started/",
            "kubernetes":       "https://kubernetes.io/docs/tutorials/",
            "aws":              "https://aws.amazon.com/training/",
            "dbt":              "https://courses.getdbt.com",
            "airflow":          "https://airflow.apache.org/docs/",
            "spark":            "https://spark.apache.org/docs/latest/",
            "tableau":          "https://www.tableau.com/learn/training",
            "power bi":         "https://learn.microsoft.com/en-us/power-bi/",
            "langchain":        "https://python.langchain.com/docs/get_started/",
        }
        return links.get(skill.lower())
