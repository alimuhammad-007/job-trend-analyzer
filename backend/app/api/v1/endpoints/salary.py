"""
backend/app/api/v1/endpoints/salary.py
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.models import Job, JobSkill, Skill
from app.schemas.schemas import SalaryBySkill, SalaryByCountry, SalaryDistribution

router = APIRouter()


@router.get("/by-skill", response_model=List[SalaryBySkill], summary="Average salary per skill")
async def salary_by_skill(
    db:    AsyncSession = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
    country: Optional[str] = Query(None),
):
    stmt = (
        select(
            Skill.name,
            func.avg(Job.salary_min).label("avg_min"),
            func.avg(Job.salary_max).label("avg_max"),
            func.min(Job.salary_min).label("min_salary"),
            func.max(Job.salary_max).label("max_salary"),
            func.count(Job.id).label("job_count"),
        )
        .join(JobSkill, Skill.id == JobSkill.skill_id)
        .join(Job, JobSkill.job_id == Job.id)
        .where(Job.is_active == True)
        .where(Job.salary_min != None)
        .where(Job.salary_currency == "USD")
    )
    if country:
        stmt = stmt.where(Job.country == country.lower())

    stmt = stmt.group_by(Skill.name)\
               .having(func.count(Job.id) >= 3)\
               .order_by(func.avg(Job.salary_max).desc())\
               .limit(limit)

    rows = (await db.execute(stmt)).all()

    return [
        SalaryBySkill(
            skill=row.name,
            avg_salary=round((row.avg_min or 0 + row.avg_max or 0) / 2, 0),
            min_salary=round(row.min_salary or 0, 0),
            max_salary=round(row.max_salary or 0, 0),
            job_count=row.job_count,
        )
        for row in rows
    ]


@router.get("/by-country", response_model=List[SalaryByCountry])
async def salary_by_country(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(
            Job.country,
            func.avg((Job.salary_min + Job.salary_max) / 2).label("avg_salary"),
            func.count(Job.id).label("job_count"),
        )
        .where(Job.is_active == True)
        .where(Job.salary_min != None)
        .where(Job.salary_currency == "USD")
        .where(Job.country != None)
        .group_by(Job.country)
        .having(func.count(Job.id) >= 5)
        .order_by(func.avg((Job.salary_min + Job.salary_max) / 2).desc())
    )
    rows = (await db.execute(stmt)).all()
    return [SalaryByCountry(country=r.country, avg_salary=round(r.avg_salary, 0), job_count=r.job_count) for r in rows]


@router.get("/distribution", response_model=SalaryDistribution)
async def salary_distribution(db: AsyncSession = Depends(get_db)):
    """Histogram buckets for the salary distribution chart."""
    buckets = ["<40k", "40-60k", "60-80k", "80-100k", "100-130k", "130-160k", "160-200k", "200k+"]
    ranges = [(0, 40000), (40000, 60000), (60000, 80000), (80000, 100000),
              (100000, 130000), (130000, 160000), (160000, 200000), (200000, 9999999)]

    counts = []
    for lo, hi in ranges:
        stmt = select(func.count(Job.id)).where(
            Job.is_active == True,
            Job.salary_min != None,
            Job.salary_currency == "USD",
            Job.salary_min >= lo,
            Job.salary_min < hi,
        )
        count = (await db.execute(stmt)).scalar_one()
        counts.append(count)

    return SalaryDistribution(buckets=buckets, counts=counts)
