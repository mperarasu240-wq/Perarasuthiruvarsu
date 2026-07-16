from datetime import datetime
from pydantic import BaseModel


class DonorResponseCreate(BaseModel):
    estimated_arrival_minutes: int | None = None
    notes: str | None = None


class DonorResponseOut(BaseModel):
    id: int
    alert_id: int
    donor_id: int
    response: str
    response_time: datetime | None
    estimated_arrival_minutes: int | None
    notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True
