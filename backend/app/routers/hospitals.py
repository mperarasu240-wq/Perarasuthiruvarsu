from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, get_current_user
from app.models.user import User, UserRole
from app.schemas.hospital import HospitalCreate, HospitalUpdate, HospitalResponse
from app.services import hospital_service

router = APIRouter(prefix="/api/hospitals", tags=["Hospitals"])


@router.get("/", response_model=list[HospitalResponse])
async def list_hospitals(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await hospital_service.get_hospitals(db, skip, limit)


@router.post("/", response_model=HospitalResponse, status_code=status.HTTP_201_CREATED)
async def create_hospital(
    data: HospitalCreate,
    email: str = Query(...),
    password: str = Query(...),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    try:
        return await hospital_service.create_hospital(db, data, email, password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{hospital_id}", response_model=HospitalResponse)
async def get_hospital(
    hospital_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hospital = await hospital_service.get_hospital(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hospital not found")
    if current_user.role != UserRole.ADMIN and current_user.id != hospital.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return hospital


@router.put("/{hospital_id}", response_model=HospitalResponse)
async def update_hospital(
    hospital_id: int,
    data: HospitalUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hospital = await hospital_service.get_hospital(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hospital not found")
    if current_user.role != UserRole.ADMIN and current_user.id != hospital.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await hospital_service.update_hospital(db, hospital, data)


@router.delete("/{hospital_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hospital(
    hospital_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    hospital = await hospital_service.get_hospital(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hospital not found")
    await hospital_service.delete_hospital(db, hospital)
