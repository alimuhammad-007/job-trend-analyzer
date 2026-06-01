"""
backend/app/api/v1/router.py
=============================
Aggregates all endpoint routers under /api/v1.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    dashboard,
    jobs,
    skills,
    salary,
    trends,
    companies,
    geographic,
    forecast,
    advisor,
    reports,
    collector,
)

api_router = APIRouter()

# Updated prefixes to match frontend API calls (api.ts)
api_router.include_router(dashboard.router,   prefix="/stats",      tags=["Dashboard/Stats"])
api_router.include_router(jobs.router,        prefix="/jobs",       tags=["Jobs"])
api_router.include_router(skills.router,      prefix="/skills",     tags=["Skills"])
api_router.include_router(salary.router,      prefix="/salary",     tags=["Salary"])
api_router.include_router(trends.router,      prefix="/trends",     tags=["Trends"])
api_router.include_router(companies.router,   prefix="/companies",  tags=["Companies"])
api_router.include_router(geographic.router,  prefix="/geo",        tags=["Geographic"])
api_router.include_router(forecast.router,    prefix="/forecast",   tags=["Forecasting"])
api_router.include_router(advisor.router,     prefix="/advisor",    tags=["AI Career Advisor"])
api_router.include_router(reports.router,     prefix="/reports",    tags=["Reports"])
api_router.include_router(collector.router,   prefix="/collector",  tags=["Data Collection"])