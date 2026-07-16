from datetime import datetime
from pydantic import BaseModel


class HospitalCreate(BaseModel):
    name: str
    phone: str
    address: str | None = None
    city: str
    state: str
    pincode: str | None = None
    license_number: str | None = None
    contact_person: str | None = None


class HospitalUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None
    license_number: str | None = None
    contact_person: str | None = None


class HospitalResponse(BaseModel):
    id: int
    user_id: int
    name: str
    phone: str
    address: str | None
    city: str
    state: str
    pincode: str | None
    license_number: str | None
    contact_person: str | None
    created_at: datetime

    class Config:
        from_attributes = True
