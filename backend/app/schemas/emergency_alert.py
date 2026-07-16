from datetime import datetime
from pydantic import BaseModel


class EmergencyAlertCreate(BaseModel):
    request_id: int
    donor_ids: list[int]
    message: str | None = None


class EmergencyAlertResponse(BaseModel):
    id: int
    request_id: int
    donor_id: int
    alert_type: str
    alert_status: str
    sent_at: datetime
    message: str | None

    class Config:
        from_attributes = True
