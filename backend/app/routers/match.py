from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin_or_hospital
from app.models.user import User
from app.services import match_service

router = APIRouter(prefix="/api/match", tags=["AI Blood Match"])


@router.post("/find-donors")
async def find_donors(
    request_id: int,
    max_distance: float = 50.0,
    max_results: int = 20,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    try:
        return await match_service.find_eligible_donors(db, request_id, max_distance, max_results)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/results/{request_id}")
async def get_match_results(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    try:
        return await match_service.find_eligible_donors(db, request_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
