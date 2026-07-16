from datetime import date, datetime
from pydantic import BaseModel, Field


class DonorCreate(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: date
    blood_group: str
    phone: str
    address: str | None = None
    city: str
    state: str
    pincode: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    medical_notes: str | None = None


class DonorUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_available: bool | None = None
    medical_notes: str | None = None


class DonorResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    date_of_birth: date
    blood_group: str
    phone: str
    address: str | None
    city: str
    state: str
    pincode: str | None
    latitude: float | None
    longitude: float | None
    last_donation_date: date | None
    is_available: bool
    medical_notes: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class DonorEligibility(BaseModel):
    donor_id: int
    eligible: bool
    days_since_last_donation: int | None
    message: str
