"""backend/app/api/v1/endpoints/geographic.py"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import Job
from app.schemas.schemas import CountryStats

router = APIRouter()

@router.get("/countries")
async def country_stats(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Job.country, func.count(Job.id).label("total"), func.sum(func.cast(Job.is_remote, func.Integer)).label("remote_count"), func.avg((Job.salary_min + Job.salary_max) / 2).label("avg_salary"))
        .where(Job.is_active == True, Job.country != None)
        .group_by(Job.country)
        .order_by(func.count(Job.id).desc())
    )
    rows = (await db.execute(stmt)).all()
    return [{"country": r.country, "job_count": r.total, "remote_count": int(r.remote_count or 0), "avg_salary": round(r.avg_salary, 0) if r.avg_salary else None} for r in rows]

@router.get("/remote-vs-onsite")
async def remote_vs_onsite(db: AsyncSession = Depends(get_db)):
    remote = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.is_remote == True))).scalar_one()
    onsite = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.is_remote == False))).scalar_one()
    total = remote + onsite
    return {"remote": remote, "onsite": onsite, "total": total, "remote_pct": round(remote / total * 100, 1) if total else 0}
