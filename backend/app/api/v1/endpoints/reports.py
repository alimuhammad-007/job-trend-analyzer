"""backend/app/api/v1/endpoints/reports.py"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.models.models import Report

router = APIRouter()

@router.get("")
async def list_reports(db: AsyncSession = Depends(get_db)):
    stmt = select(Report).order_by(desc(Report.generated_at)).limit(20)
    reports = (await db.execute(stmt)).scalars().all()
    return [{"id": r.id, "title": r.title, "type": r.report_type, "generated_at": r.generated_at} for r in reports]
