from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donor_response import DonorResponse, ResponseChoice
from app.models.emergency_alert import EmergencyAlert


async def accept_alert(db: AsyncSession, alert_id: int, donor_id: int, estimated_arrival: int | None = None, notes: str | None = None) -> DonorResponse:
    alert = await db.get(EmergencyAlert, alert_id)
    if not alert or alert.donor_id != donor_id:
        raise ValueError("Alert not found or not yours")

    existing = await db.execute(
        select(DonorResponse).where(DonorResponse.alert_id == alert_id, DonorResponse.donor_id == donor_id)
    )
    resp = existing.scalar_one_or_none()

    if resp:
        resp.response = ResponseChoice.ACCEPTED
        resp.response_time = datetime.now(timezone.utc)
        resp.estimated_arrival_minutes = estimated_arrival
        resp.notes = notes
    else:
        resp = DonorResponse(
            alert_id=alert_id,
            donor_id=donor_id,
            response=ResponseChoice.ACCEPTED,
            response_time=datetime.now(timezone.utc),
            estimated_arrival_minutes=estimated_arrival,
            notes=notes,
        )
        db.add(resp)

    await db.commit()
    await db.refresh(resp)
    return resp


async def decline_alert(db: AsyncSession, alert_id: int, donor_id: int) -> DonorResponse:
    alert = await db.get(EmergencyAlert, alert_id)
    if not alert or alert.donor_id != donor_id:
        raise ValueError("Alert not found or not yours")

    existing = await db.execute(
        select(DonorResponse).where(DonorResponse.alert_id == alert_id, DonorResponse.donor_id == donor_id)
    )
    resp = existing.scalar_one_or_none()

    if resp:
        resp.response = ResponseChoice.DECLINED
        resp.response_time = datetime.now(timezone.utc)
    else:
        resp = DonorResponse(
            alert_id=alert_id,
            donor_id=donor_id,
            response=ResponseChoice.DECLINED,
            response_time=datetime.now(timezone.utc),
        )
        db.add(resp)

    await db.commit()
    await db.refresh(resp)
    return resp


async def get_responses_for_request(db: AsyncSession, request_id: int):
    result = await db.execute(
        select(DonorResponse)
        .join(EmergencyAlert)
        .where(EmergencyAlert.request_id == request_id)
        .order_by(DonorResponse.created_at.desc())
    )
    return result.scalars().all()
