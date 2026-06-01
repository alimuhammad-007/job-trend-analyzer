"""backend/app/api/v1/endpoints/trends.py"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, distinct
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import TrendSnapshot, Skill
from app.schemas.schemas import SkillTrend, TrendPoint, SkillOut

router = APIRouter()

@router.get("/available", summary="Skills that have trend data")
async def available_trend_skills(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, ge=1, le=200),
):
    """
    Returns skill names for which at least one TrendSnapshot row exists.
    """
    stmt = (
        select(Skill.name, Skill.category, func.count(TrendSnapshot.id).label("snap_count"))
        .join(TrendSnapshot, TrendSnapshot.skill_id == Skill.id)
        .group_by(Skill.id, Skill.name, Skill.category)
        .order_by(func.count(TrendSnapshot.id).desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return [{"name": r.name, "category": r.category, "snapshots": r.snap_count} for r in rows]

@router.get("/skill/{skill_name}", response_model=SkillTrend)
async def skill_trend(
    skill_name:  str,
    period_type: str = Query("monthly", enum=["weekly", "monthly"]),
    db: AsyncSession = Depends(get_db),
):
    """
    Time-series demand data for a single skill.
    """
    skill_row = (
        await db.execute(
            select(Skill).where(func.lower(Skill.name) == skill_name.lower().strip())
        )
    ).scalar_one_or_none()
    
    if not skill_row:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_name}' not found")
        
    stmt = (
        select(TrendSnapshot)
        .where(
            TrendSnapshot.skill_id   == skill_row.id,
            TrendSnapshot.period_type == period_type,
        )
        .order_by(TrendSnapshot.period)
    )
    snaps = (await db.execute(stmt)).scalars().all()
    points = [
        TrendPoint(
            period=s.period,
            period_type=s.period_type,
            job_count=s.job_count,
            pct_of_jobs=s.pct_of_jobs,
        )
        for s in snaps
    ]
    return SkillTrend(
        skill=SkillOut(id=skill_row.id, name=skill_row.name, category=skill_row.category),
        points=points,
    )

@router.get("/compare", summary="Compare multiple skills over time")
async def compare_skills(
    skills:      str = Query(..., description="Comma-separated skill names (max 6)"),
    period_type: str = Query("monthly", enum=["weekly", "monthly"]),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns a dict of { skill_name: [{ period, job_count, pct }] }.
    """
    names  = [s.strip().lower() for s in skills.split(",") if s.strip()][:6]
    result: dict = {}
    for name in names:
        skill_row = (
            await db.execute(
                select(Skill).where(func.lower(Skill.name) == name)
            )
        ).scalar_one_or_none()
        
        if not skill_row:
            result[name] = []
            continue
            
        stmt = (
            select(TrendSnapshot)
            .where(
                TrendSnapshot.skill_id   == skill_row.id,
                TrendSnapshot.period_type == period_type,
            )
            .order_by(TrendSnapshot.period)
        )
        snaps = (await db.execute(stmt)).scalars().all()
        result[name] = [
            {"period": s.period, "job_count": s.job_count, "pct": s.pct_of_jobs}
            for s in snaps
        ]
    return result