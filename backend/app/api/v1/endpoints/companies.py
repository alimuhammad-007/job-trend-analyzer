"""backend/app/api/v1/endpoints/companies.py"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import Job
from app.schemas.schemas import CompanyOut

router = APIRouter()

@router.get("", response_model=List[CompanyOut], summary="Top hiring companies")
async def list_companies(db: AsyncSession = Depends(get_db), limit: int = Query(20, ge=1, le=100), country: Optional[str] = Query(None)):
    stmt = (
        select(Job.company, Job.country, func.count(Job.id).label("job_count"), func.avg((Job.salary_min + Job.salary_max) / 2).label("avg_salary"), func.max(Job.date_collected).label("last_seen"))
        .where(Job.is_active == True, Job.company != None)
    )
    if country:
        stmt = stmt.where(Job.country == country.lower())
    stmt = stmt.group_by(Job.company, Job.country).order_by(desc("job_count")).limit(limit)
    rows = (await db.execute(stmt)).all()
    return [CompanyOut(id=i, name=r.company, country=r.country, job_count=r.job_count, avg_salary=round(r.avg_salary, 0) if r.avg_salary else None, last_seen=r.last_seen) for i, r in enumerate(rows, 1)]
