from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User, UserRole
from app.schemas.donor_response import DonorResponseOut, DonorResponseCreate
from app.services import response_service, donor_service

router = APIRouter(prefix="/api/responses", tags=["Donor Responses"])


@router.post("/{alert_id}/accept")
async def accept_alert(
    alert_id: int,
    data: DonorResponseCreate | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.DONOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only donors can respond")
    donor = await donor_service.get_donor_by_user_id(db, current_user.id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor profile not found")
    try:
        arrival = data.estimated_arrival_minutes if data else None
        notes = data.notes if data else None
        return await response_service.accept_alert(db, alert_id, donor.id, arrival, notes)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{alert_id}/decline")
async def decline_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.DONOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only donors can respond")
    donor = await donor_service.get_donor_by_user_id(db, current_user.id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor profile not found")
    try:
        return await response_service.decline_alert(db, alert_id, donor.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{request_id}")
async def get_responses(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await response_service.get_responses_for_request(db, request_id)
