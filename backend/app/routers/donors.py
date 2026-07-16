from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, get_current_user
from app.models.user import User, UserRole
from app.schemas.donor import DonorCreate, DonorUpdate, DonorResponse, DonorEligibility
from app.services import donor_service

router = APIRouter(prefix="/api/donors", tags=["Donors"])


@router.get("/", response_model=list[DonorResponse])
async def list_donors(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await donor_service.get_donors(db, skip, limit)


@router.post("/", response_model=DonorResponse, status_code=status.HTTP_201_CREATED)
async def create_donor(
    data: DonorCreate,
    email: str = Query(...),
    password: str = Query(...),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    try:
        return await donor_service.create_donor(db, data, email, password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{donor_id}", response_model=DonorResponse)
async def get_donor(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = await donor_service.get_donor(db, donor_id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")
    if current_user.role != UserRole.ADMIN and current_user.id != donor.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return donor


@router.put("/{donor_id}", response_model=DonorResponse)
async def update_donor(
    donor_id: int,
    data: DonorUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = await donor_service.get_donor(db, donor_id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")
    if current_user.role != UserRole.ADMIN and current_user.id != donor.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await donor_service.update_donor(db, donor, data)


@router.delete("/{donor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_donor(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    donor = await donor_service.get_donor(db, donor_id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")
    await donor_service.delete_donor(db, donor)


@router.get("/{donor_id}/donations")
async def donor_donations(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = await donor_service.get_donor(db, donor_id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")
    if current_user.role != UserRole.ADMIN and current_user.id != donor.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    from app.services.donation_service import get_donations_by_donor
    return await get_donations_by_donor(db, donor_id)


@router.get("/{donor_id}/eligibility", response_model=DonorEligibility)
async def donor_eligibility(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = await donor_service.get_donor(db, donor_id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")
    if current_user.role != UserRole.ADMIN and current_user.id != donor.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await donor_service.get_donor_eligibility(donor)
