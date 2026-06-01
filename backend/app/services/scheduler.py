"""backend/app/services/scheduler.py — APScheduler for daily collection."""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from app.core.config import settings

logger = logging.getLogger(__name__)
_scheduler: AsyncIOScheduler | None = None

async def _run_collection():
    from app.db.database import AsyncSessionLocal
    from app.services.agents.collector_agent import CollectorAgent
    async with AsyncSessionLocal() as db:
        agent = CollectorAgent(db)
        summary = await agent.collect_all()
        logger.info("Scheduled collection complete: %s", summary)

async def start_scheduler():
    global _scheduler
    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(
        _run_collection,
        trigger=CronTrigger(hour=settings.COLLECTION_SCHEDULE_HOUR, minute=0),
        id="daily_collection",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("Scheduler ready — collection runs daily at %02d:00", settings.COLLECTION_SCHEDULE_HOUR)

async def stop_scheduler():
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
