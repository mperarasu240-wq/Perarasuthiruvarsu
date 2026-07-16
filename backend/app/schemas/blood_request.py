from datetime import date, datetime
from pydantic import BaseModel


class BloodRequestCreate(BaseModel):
    hospital_id: int
    blood_group: str
    quantity_ml: float
    is_emergency: bool = False
    urgency: str = "medium"
    patient_name: str | None = None
    patient_age: int | None = None
    diagnosis: str | None = None
    notes: str | None = None


class BloodRequestStatusUpdate(BaseModel):
    status: str


class BloodRequestResponse(BaseModel):
    id: int
    hospital_id: int
    blood_group: str
    quantity_ml: float
    is_emergency: bool
    urgency: str
    status: str
    patient_name: str | None
    patient_age: int | None
    diagnosis: str | None
    requested_date: date | None
    fulfilled_date: date | None
    notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True
