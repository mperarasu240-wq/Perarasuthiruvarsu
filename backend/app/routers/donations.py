from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, require_admin_or_donor, get_current_user
from app.models.user import User, UserRole
from app.schemas.donation import DonationCreate, DonationStatusUpdate, DonationResponse
from app.services import donation_service, donor_service

router = APIRouter(prefix="/api/donations", tags=["Donations"])


@router.get("/", response_model=list[DonationResponse])
async def list_donations(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await donation_service.get_donations(db, skip, limit)


@router.post("/", response_model=DonationResponse, status_code=status.HTTP_201_CREATED)
async def create_donation(
    data: DonationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_donor),
):
    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if donor:
            data.donor_id = donor.id
            data.blood_group = donor.blood_group.value
    return await donation_service.create_donation(db, data)


@router.get("/history")
async def donation_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor_id = None
    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if donor:
            donor_id = donor.id
    return await donation_service.get_donation_history(db, current_user.role.value, current_user.id, donor_id)


@router.get("/{donation_id}", response_model=DonationResponse)
async def get_donation(
    donation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donation = await donation_service.get_donation(db, donation_id)
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")
    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if not donor or donor.id != donation.donor_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return donation


@router.put("/{donation_id}/status", response_model=DonationResponse)
async def update_donation_status(
    donation_id: int,
    data: DonationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donation = await donation_service.get_donation(db, donation_id)
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if not donor or donor.id != donation.donor_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        if data.status not in ("on_the_way",):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Donors can only update to on_the_way")

    return await donation_service.update_donation_status(db, donation, data.status)
