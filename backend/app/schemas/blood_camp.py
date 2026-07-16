from datetime import date, datetime, time
from pydantic import BaseModel


class BloodCampCreate(BaseModel):
    name: str
    description: str | None = None
    address: str
    city: str
    state: str
    pincode: str | None = None
    camp_date: date
    start_time: time
    end_time: time
    organizer: str | None = None
    contact_phone: str | None = None
    max_capacity: int | None = None


class BloodCampUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None
    camp_date: date | None = None
    start_time: time | None = None
    end_time: time | None = None
    organizer: str | None = None
    contact_phone: str | None = None
    status: str | None = None
    max_capacity: int | None = None


class BloodCampResponse(BaseModel):
    id: int
    name: str
    description: str | None
    address: str
    city: str
    state: str
    pincode: str | None
    camp_date: date
    start_time: time
    end_time: time
    organizer: str | None
    contact_phone: str | None
    status: str
    max_capacity: int | None
    created_at: datetime

    class Config:
        from_attributes = True


class CampRegistrationResponse(BaseModel):
    id: int
    camp_id: int
    donor_id: int
    registration_date: date | None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
