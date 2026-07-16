from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.emergency_alert import EmergencyAlert, AlertType, AlertStatus
from app.models.blood_request import BloodRequest
from app.schemas.emergency_alert import EmergencyAlertCreate


async def send_alerts(db: AsyncSession, data: EmergencyAlertCreate) -> list[EmergencyAlert]:
    alerts = []
    for donor_id in data.donor_ids:
        alert = EmergencyAlert(
            request_id=data.request_id,
            donor_id=donor_id,
            alert_type=AlertType.APP,
            alert_status=AlertStatus.SENT,
            message=data.message or "Emergency: Blood needed urgently near you. Please respond.",
        )
        db.add(alert)
        alerts.append(alert)

    await db.commit()
    for a in alerts:
        await db.refresh(a)
    return alerts


async def get_all_alerts(db: AsyncSession):
    result = await db.execute(select(EmergencyAlert).order_by(EmergencyAlert.sent_at.desc()))
    return result.scalars().all()


async def get_donor_alerts(db: AsyncSession, donor_id: int):
    result = await db.execute(
        select(EmergencyAlert).where(EmergencyAlert.donor_id == donor_id).order_by(EmergencyAlert.sent_at.desc())
    )
    return result.scalars().all()
