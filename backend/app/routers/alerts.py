from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin, get_current_user
from app.models.user import User, UserRole
from app.schemas.emergency_alert import EmergencyAlertCreate, EmergencyAlertResponse
from app.services import alert_service, donor_service

router = APIRouter(prefix="/api/alerts", tags=["Emergency Alerts"])


@router.post("/send", response_model=list[EmergencyAlertResponse])
async def send_alerts(
    data: EmergencyAlertCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await alert_service.send_alerts(db, data)


@router.get("/")
async def get_all_alerts(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await alert_service.get_all_alerts(db)


@router.get("/donor/{donor_id}")
async def get_donor_alerts(
    donor_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == UserRole.DONOR:
        donor = await donor_service.get_donor_by_user_id(db, current_user.id)
        if not donor or donor.id != donor_id:
            from fastapi import HTTPException, status
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await alert_service.get_donor_alerts(db, donor_id)
