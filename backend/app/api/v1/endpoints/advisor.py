"""backend/app/api/v1/endpoints/advisor.py"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.schemas.schemas import CareerAdviceRequest, CareerAdviceResponse
from app.services.agents.career_advisor_agent import CareerAdvisorAgent

router = APIRouter()

@router.post("/advice", response_model=CareerAdviceResponse)
async def get_advice(request: CareerAdviceRequest, db: AsyncSession = Depends(get_db)):
    agent = CareerAdvisorAgent(db)
    return await agent.advise(request)
