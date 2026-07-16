from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, get_current_user
from app.models.user import User, UserRole
from app.schemas.blood_camp import BloodCampCreate, BloodCampUpdate, BloodCampResponse, CampRegistrationResponse
from app.services import camp_service, donor_service

router = APIRouter(prefix="/api/camps", tags=["Blood Camps"])


@router.get("/", response_model=list[BloodCampResponse])
async def list_camps(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
):
    return await camp_service.get_camps(db, skip, limit)


@router.get("/upcoming", response_model=list[BloodCampResponse])
async def upcoming_camps(db: AsyncSession = Depends(get_db)):
    return await camp_service.get_upcoming_camps(db)


@router.post("/", response_model=BloodCampResponse, status_code=status.HTTP_201_CREATED)
async def create_camp(
    data: BloodCampCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await camp_service.create_camp(db, data)


@router.get("/{camp_id}", response_model=BloodCampResponse)
async def get_camp(
    camp_id: int,
    db: AsyncSession = Depends(get_db),
):
    camp = await camp_service.get_camp(db, camp_id)
    if not camp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camp not found")
    return camp


@router.put("/{camp_id}", response_model=BloodCampResponse)
async def update_camp(
    camp_id: int,
    data: BloodCampUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    camp = await camp_service.get_camp(db, camp_id)
    if not camp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camp not found")
    return await camp_service.update_camp(db, camp, data)


@router.delete("/{camp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_camp(
    camp_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    camp = await camp_service.get_camp(db, camp_id)
    if not camp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camp not found")
    await camp_service.delete_camp(db, camp)


@router.post("/{camp_id}/register")
async def register_for_camp(
    camp_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.DONOR and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only donors can register")
    donor = await donor_service.get_donor_by_user_id(db, current_user.id)
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor profile not found")
    try:
        return await camp_service.register_for_camp(db, camp_id, donor.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{camp_id}/registrations")
async def camp_registrations(
    camp_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await camp_service.get_camp_registrations(db, camp_id)
