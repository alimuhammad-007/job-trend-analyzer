"""
backend/app/api/v1/endpoints/dashboard.py
==========================================
Updated to match /stats/dashboard route prefix.
"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import Job, Skill, JobSkill, Company
from app.schemas.schemas import DashboardStats, SkillWithCount, CompanyOut

router = APIRouter()

@router.get("/dashboard", response_model=DashboardStats, summary="Aggregated dashboard KPIs")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns all stats for the dashboard overview. 
    Matches route: /api/v1/stats/dashboard
    """
    now = datetime.now(timezone.utc)
    last_7  = now - timedelta(days=7)
    last_30 = now - timedelta(days=30)
    prev_30 = now - timedelta(days=60)

    # ── Total jobs ────────────────────────────────────────────────────────
    total_jobs = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True))).scalar_one()

    jobs_7d = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.date_collected >= last_7))).scalar_one()
    jobs_30d = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.date_collected >= last_30))).scalar_one()
    jobs_prev_30d = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.date_collected >= prev_30, Job.date_collected < last_30))).scalar_one()

    hiring_growth = round((jobs_30d - jobs_prev_30d) / jobs_prev_30d * 100, 1) if jobs_prev_30d > 0 else 0.0

    # ── Remote % ──────────────────────────────────────────────────────────
    remote_count = (await db.execute(select(func.count(Job.id)).where(Job.is_active == True, Job.is_remote == True))).scalar_one()
    remote_pct = round(remote_count / total_jobs * 100, 1) if total_jobs else 0.0

    # ── Totals ────────────────────────────────────────────────────────────
    total_companies = (await db.execute(select(func.count(Company.id)))).scalar_one()
    total_skills = (await db.execute(select(func.count(Skill.id)))).scalar_one()

    # ── Top 10 skills ─────────────────────────────────────────────────────
    skills_stmt = (
        select(Skill.id, Skill.name, Skill.category, func.count(JobSkill.job_id).label("job_count"))
        .join(JobSkill, Skill.id == JobSkill.skill_id)
        .join(Job, JobSkill.job_id == Job.id)
        .where(Job.is_active == True)
        .group_by(Skill.id, Skill.name, Skill.category)
        .order_by(func.count(JobSkill.job_id).desc())
        .limit(10)
    )
    skill_rows = (await db.execute(skills_stmt)).all()
    top_skills = [
        SkillWithCount(id=r.id, name=r.name, category=r.category, job_count=r.job_count, pct=round(r.job_count / total_jobs * 100, 1) if total_jobs else 0)
        for r in skill_rows
    ]

    # ── Top 8 companies ────────────────────────────────────────────────────
    co_stmt = select(Company).order_by(Company.job_count.desc()).limit(8)
    co_rows = (await db.execute(co_stmt)).scalars().all()
    top_companies = [
        CompanyOut(id=co.id, name=co.name, country=co.country, job_count=co.job_count, avg_salary=co.avg_salary, last_seen=co.last_seen)
        for co in co_rows
    ]

    return DashboardStats(
        total_jobs=total_jobs, jobs_last_7_days=jobs_7d, jobs_last_30_days=jobs_30d,
        total_companies=total_companies, total_skills_tracked=total_skills,
        remote_pct=remote_pct, top_skills=top_skills, top_companies=top_companies,
        hiring_growth_pct=hiring_growth, last_updated=now,
    )

# Ek aur route add kar dein taake /stats/top-skills call na phanse
@router.get("/top-skills")
async def get_top_skills_only(db: AsyncSession = Depends(get_db)):
    # Yahan sirf top skills return kar dein
    return {"message": "Use /dashboard for full stats"}