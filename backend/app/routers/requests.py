from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, require_admin_or_hospital, get_current_user
from app.models.user import User, UserRole
from app.schemas.blood_request import BloodRequestCreate, BloodRequestStatusUpdate, BloodRequestResponse
from app.services import request_service, hospital_service

router = APIRouter(prefix="/api/requests", tags=["Blood Requests"])


@router.get("/", response_model=list[BloodRequestResponse])
async def list_requests(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_hospital),
):
    hospital_id = None
    if current_user.role == UserRole.HOSPITAL:
        hospital = await hospital_service.get_hospital_by_user_id(db, current_user.id)
        if hospital:
            hospital_id = hospital.id
    return await request_service.get_requests(db, skip, limit, hospital_id)


@router.post("/", response_model=BloodRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_request(
    data: BloodRequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_hospital),
):
    if current_user.role == UserRole.HOSPITAL:
        hospital = await hospital_service.get_hospital_by_user_id(db, current_user.id)
        if hospital:
            data.hospital_id = hospital.id
    return await request_service.create_request(db, data)


@router.get("/{request_id}", response_model=BloodRequestResponse)
async def get_request(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_hospital),
):
    req = await request_service.get_request(db, request_id)
    if not req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    if current_user.role == UserRole.HOSPITAL:
        hospital = await hospital_service.get_hospital_by_user_id(db, current_user.id)
        if not hospital or hospital.id != req.hospital_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return req


@router.put("/{request_id}/status", response_model=BloodRequestResponse)
async def update_request_status(
    request_id: int,
    data: BloodRequestStatusUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    req = await request_service.get_request(db, request_id)
    if not req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    return await request_service.update_request_status(db, req, data.status)


@router.post("/{request_id}/emergency")
async def mark_emergency(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin_or_hospital),
):
    req = await request_service.get_request(db, request_id)
    if not req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    if current_user.role == UserRole.HOSPITAL:
        hospital = await hospital_service.get_hospital_by_user_id(db, current_user.id)
        if not hospital or hospital.id != req.hospital_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    req.is_emergency = True
    req.status = "matching"
    await db.commit()
    await db.refresh(req)
    return {"message": "Request marked as emergency", "request_id": req.id}
