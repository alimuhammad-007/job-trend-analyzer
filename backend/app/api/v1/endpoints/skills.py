"""
backend/app/api/v1/endpoints/skills.py
========================================
Skill demand analytics endpoints.

GET /api/v1/skills               - All skills ranked by demand
GET /api/v1/skills/top           - Top N skills (dashboard widget)
GET /api/v1/skills/by-category   - Grouped by category (language/tool/etc.)
GET /api/v1/skills/compare       - Compare multiple skills head-to-head
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.models import Skill, JobSkill, Job
from app.schemas.schemas import SkillWithCount

router = APIRouter()


@router.get("", response_model=List[SkillWithCount], summary="All skills ranked by demand")
async def list_skills(
    db:       AsyncSession = Depends(get_db),
    limit:    int          = Query(50, ge=1, le=200),
    category: Optional[str] = Query(None, description="Filter by skill category"),
    country:  Optional[str] = Query(None),
    is_remote: Optional[bool] = Query(None),
):
    """
    Returns skills ranked by the number of jobs that mention them.
    Optionally filter by skill category, country, or remote status.
    """
    # Base: count of active jobs mentioning each skill
    stmt = (
        select(
            Skill.id,
            Skill.name,
            Skill.category,
            func.count(JobSkill.job_id).label("job_count"),
        )
        .join(JobSkill, Skill.id == JobSkill.skill_id)
        .join(Job, JobSkill.job_id == Job.id)
        .where(Job.is_active == True)
    )

    if category:
        stmt = stmt.where(Skill.category == category)

    if country:
        stmt = stmt.where(Job.country == country.lower())

    if is_remote is not None:
        stmt = stmt.where(Job.is_remote == is_remote)

    stmt = stmt.group_by(Skill.id, Skill.name, Skill.category)\
               .order_by(desc("job_count"))\
               .limit(limit)

    rows = (await db.execute(stmt)).all()

    # Calculate total job count for percentage
    total_stmt = select(func.count(Job.id)).where(Job.is_active == True)
    total_jobs = (await db.execute(total_stmt)).scalar_one() or 1

    return [
        SkillWithCount(
            id=row.id,
            name=row.name,
            category=row.category,
            job_count=row.job_count,
            pct=round(row.job_count / total_jobs * 100, 1),
        )
        for row in rows
    ]


@router.get("/top", response_model=List[SkillWithCount], summary="Top N skills for dashboard")
async def top_skills(
    db:    AsyncSession = Depends(get_db),
    limit: int          = Query(10, ge=1, le=30),
):
    """Lightweight endpoint for the dashboard overview widget."""
    return await list_skills(db=db, limit=limit)


@router.get("/by-category", summary="Skills grouped by category")
async def skills_by_category(db: AsyncSession = Depends(get_db)):
    """
    Returns a dict mapping category → list of top skills.
    Used for the skill wheel / radar chart on the Skills Analysis page.
    """
    stmt = (
        select(
            Skill.category,
            Skill.name,
            func.count(JobSkill.job_id).label("job_count"),
        )
        .join(JobSkill, Skill.id == JobSkill.skill_id)
        .join(Job, JobSkill.job_id == Job.id)
        .where(Job.is_active == True)
        .group_by(Skill.category, Skill.name)
        .order_by(Skill.category, desc("job_count"))
    )

    rows = (await db.execute(stmt)).all()

    grouped: dict = {}
    for row in rows:
        cat = row.category or "other"
        grouped.setdefault(cat, []).append(
            {"name": row.name, "job_count": row.job_count}
        )

    return grouped
