from datetime import datetime
from pydantic import BaseModel


class ConfirmedDonorCreate(BaseModel):
    request_id: int
    donor_id: int
    notes: str | None = None


class ConfirmedDonorStatusUpdate(BaseModel):
    status: str  # confirmed, on_the_way, arrived, completed, cancelled


class ConfirmedDonorResponse(BaseModel):
    id: int
    request_id: int
    donor_id: int
    donation_id: int | None
    status: str
    confirmed_at: datetime
    notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True
