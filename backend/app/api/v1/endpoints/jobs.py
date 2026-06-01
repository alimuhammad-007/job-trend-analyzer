"""
backend/app/api/v1/endpoints/jobs.py
=====================================
Job listing endpoints — paginated, filterable, searchable.

GET /api/v1/jobs         - Paginated list with filters
GET /api/v1/jobs/{id}    - Single job detail
GET /api/v1/jobs/stats   - Quick aggregate stats
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.database import get_db
from app.models.models import Job, JobSkill, Skill
from app.schemas.schemas import JobOut, JobSummary, PaginatedJobs

router = APIRouter()


@router.get("", response_model=PaginatedJobs, summary="List jobs with filters")
async def list_jobs(
    db:              AsyncSession = Depends(get_db),
    search:          Optional[str]   = Query(None, description="Full-text search on title, company, description"),
    country:         Optional[str]   = Query(None, description="ISO 2-letter country code"),
    is_remote:       Optional[bool]  = Query(None),
    employment_type: Optional[str]   = Query(None, enum=["full-time", "part-time", "contract", "internship"]),
    salary_min:      Optional[float] = Query(None, ge=0),
    salary_max:      Optional[float] = Query(None, ge=0),
    source:          Optional[str]   = Query(None, enum=["remoteok", "adzuna", "jsearch"]),
    skill:           Optional[str]   = Query(None, description="Filter by skill name"),
    page:            int             = Query(1, ge=1),
    page_size:       int             = Query(20, ge=1, le=100),
    sort_by:         str             = Query("date_posted", enum=["date_posted", "salary_min", "salary_max"]),
    sort_order:      str             = Query("desc", enum=["asc", "desc"]),
):
    """
    Returns a paginated list of jobs. All filters are optional and combinable.

    Example queries:
      /api/v1/jobs?country=us&is_remote=true&skill=python&page_size=50
      /api/v1/jobs?search=machine+learning&salary_min=80000
    """
    # ── Base query ────────────────────────────────────────────────────────
    stmt = select(Job).where(Job.is_active == True)

    # ── Apply filters ─────────────────────────────────────────────────────
    if search:
        pattern = f"%{search.lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(Job.title).like(pattern),
                func.lower(Job.company).like(pattern),
                func.lower(Job.description).like(pattern),
            )
        )

    if country:
        stmt = stmt.where(Job.country == country.lower())

    if is_remote is not None:
        stmt = stmt.where(Job.is_remote == is_remote)

    if employment_type:
        stmt = stmt.where(Job.employment_type == employment_type)

    if salary_min is not None:
        stmt = stmt.where(
            or_(Job.salary_min >= salary_min, Job.salary_max >= salary_min)
        )

    if salary_max is not None:
        stmt = stmt.where(
            or_(Job.salary_max <= salary_max, Job.salary_min <= salary_max)
        )

    if source:
        stmt = stmt.where(Job.source == source)

    if skill:
        # Join through job_skills → skills
        stmt = stmt.join(JobSkill, Job.id == JobSkill.job_id)\
                   .join(Skill, JobSkill.skill_id == Skill.id)\
                   .where(func.lower(Skill.name) == skill.lower())

    # ── Count total (before pagination) ──────────────────────────────────
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    # ── Sorting ───────────────────────────────────────────────────────────
    sort_col = getattr(Job, sort_by, Job.date_posted)
    stmt = stmt.order_by(sort_col.desc() if sort_order == "desc" else sort_col.asc())

    # ── Pagination ────────────────────────────────────────────────────────
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)

    # ── Eager-load skills ─────────────────────────────────────────────────
    stmt = stmt.options(selectinload(Job.skills).selectinload(JobSkill.skill))

    result = await db.execute(stmt)
    jobs = result.scalars().all()

    # ── Serialize ─────────────────────────────────────────────────────────
    items = []
    for job in jobs:
        skill_names = [js.skill.name for js in job.skills if js.skill]
        items.append(
            JobSummary(
                **{
                    k: getattr(job, k)
                    for k in JobSummary.model_fields
                    if k != "skills" and hasattr(job, k)
                },
                skills=skill_names,
            )
        )

    return PaginatedJobs(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),   # ceiling division
    )


@router.get("/{job_id}", response_model=JobOut, summary="Get single job detail")
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Job)
        .where(Job.id == job_id)
        .options(selectinload(Job.skills).selectinload(JobSkill.skill))
    )
    result = await db.execute(stmt)
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    skill_names = [js.skill.name for js in job.skills if js.skill]
    return JobOut(
        **{k: getattr(job, k) for k in JobOut.model_fields if k != "skills" and hasattr(job, k)},
        skills=skill_names,
    )
