from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.blood_request import BloodRequest, RequestStatus, Urgency
from app.schemas.blood_request import BloodRequestCreate


async def get_requests(db: AsyncSession, skip: int = 0, limit: int = 20, hospital_id: int | None = None):
    query = select(BloodRequest)
    if hospital_id:
        query = query.where(BloodRequest.hospital_id == hospital_id)
    result = await db.execute(query.offset(skip).limit(limit).order_by(BloodRequest.created_at.desc()))
    return result.scalars().all()


async def get_request(db: AsyncSession, request_id: int) -> BloodRequest | None:
    result = await db.execute(select(BloodRequest).where(BloodRequest.id == request_id))
    return result.scalar_one_or_none()


async def create_request(db: AsyncSession, data: BloodRequestCreate) -> BloodRequest:
    req = BloodRequest(
        **data.model_dump(),
        requested_date=date.today(),
        status=RequestStatus.MATCHING if data.is_emergency else RequestStatus.PENDING,
    )
    db.add(req)
    await db.commit()
    await db.refresh(req)
    return req


async def update_request_status(db: AsyncSession, req: BloodRequest, status: str) -> BloodRequest:
    req.status = RequestStatus(status)
    if status == "fulfilled":
        req.fulfilled_date = date.today()
    await db.commit()
    await db.refresh(req)
    return req
