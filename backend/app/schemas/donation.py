from datetime import date, datetime
from pydantic import BaseModel


class DonationCreate(BaseModel):
    donor_id: int
    blood_group: str
    quantity_ml: float = 450.0
    donation_date: date | None = None
    camp_id: int | None = None
    hemoglobin_level: float | None = None
    notes: str | None = None


class DonationStatusUpdate(BaseModel):
    status: str  # pending, on_the_way, completed, rejected


class DonationResponse(BaseModel):
    id: int
    donor_id: int
    request_id: int | None
    blood_group: str
    quantity_ml: float
    donation_date: date | None
    camp_id: int | None
    status: str
    hemoglobin_level: float | None
    notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True
