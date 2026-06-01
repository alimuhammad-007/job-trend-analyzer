"""backend/app/api/v1/endpoints/forecast.py"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import Skill, TrendSnapshot
from app.services.agents.forecast_agent import ForecastAgent

router = APIRouter()

@router.get("/skills", summary="Skills with enough data to forecast")
async def forecastable_skills(
    db:    AsyncSession = Depends(get_db),
    limit: int = Query(30, ge=1, le=100),
    min_points: int = Query(3, ge=2, le=24, description="Minimum monthly data points required"),
):
    """
    Returns skills that have enough monthly snapshots to generate a meaningful forecast.
    """
    stmt = (
        select(Skill.name, Skill.category, func.count(TrendSnapshot.id).label("n"))
        .join(TrendSnapshot, TrendSnapshot.skill_id == Skill.id)
        .where(TrendSnapshot.period_type == "monthly")
        .group_by(Skill.id, Skill.name, Skill.category)
        .having(func.count(TrendSnapshot.id) >= min_points)
        .order_by(func.count(TrendSnapshot.id).desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return [{"name": r.name, "category": r.category, "data_points": r.n} for r in rows]

@router.get("/skill/{skill_name}", summary="Demand forecast for a skill")
async def forecast_skill(
    skill_name: str,
    periods:    int = Query(6, ge=1, le=24, description="Future monthly periods to predict"),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns demand forecast for a skill. If insufficient data (<3 points), 
    returns an empty forecast response instead of crashing.
    """
    # 1. Validate the skill name exists in our taxonomy
    skill_row = (
        await db.execute(
            select(Skill).where(func.lower(Skill.name) == skill_name.lower().strip())
        )
    ).scalar_one_or_none()
    
    if not skill_row:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_name}' not found")
    
    # 2. Use the ForecastAgent to compute the prediction
    agent  = ForecastAgent(db)
    result = await agent.forecast(skill_name, periods=periods)
    
    return result