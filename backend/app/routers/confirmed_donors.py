from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User, UserRole
from app.schemas.confirmed_donor import ConfirmedDonorCreate, ConfirmedDonorStatusUpdate, ConfirmedDonorResponse
from app.services import confirmed_donor_service, donor_service

router = APIRouter(prefix="/api/confirmed-donors", tags=["Confirmed Donors"])


@router.get("/{request_id}", response_model=list[ConfirmedDonorResponse])
async def get_confirmed_donors(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return await confirmed_donor_service.get_confirmed_donors_for_request(db, request_id)


@router.post("/{request_id}/confirm", response_model=ConfirmedDonorResponse)
async def confirm_donor(
    request_id: int,
    donor_id: int,
    notes: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await confirmed_donor_service.confirm_donor(db, request_id, donor_id, notes)


@router.put("/{id}/status", response_model=ConfirmedDonorResponse)
async def update_status(
    id: int,
    data: ConfirmedDonorStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.models.confirmed_donor import ConfirmedDonor
    from sqlalchemy import select
    result = await db.execute(select(ConfirmedDonor).where(ConfirmedDonor.id == id))
    cd = result.scalar_one_or_none()
    if not cd:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")

    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if not donor or donor.id != cd.donor_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        if data.status not in ("on_the_way",):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Donors can only set on_the_way status")

    return await confirmed_donor_service.update_confirmed_donor_status(db, cd, data.status)


@router.get("/donor/{donor_id}")
async def donor_confirmed_entries(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if not donor or donor.id != donor_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await confirmed_donor_service.get_confirmed_donors_for_donor(db, donor_id)
