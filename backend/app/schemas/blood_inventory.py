from datetime import date, datetime
from pydantic import BaseModel


class InventoryCreate(BaseModel):
    blood_group: str
    quantity_ml: float
    donation_id: int | None = None
    expiry_date: date


class InventoryUpdate(BaseModel):
    status: str | None = None
    quantity_ml: float | None = None


class InventoryResponse(BaseModel):
    id: int
    blood_group: str
    quantity_ml: float
    donation_id: int | None
    expiry_date: date
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class InventorySummary(BaseModel):
    blood_group: str
    total_units: int
    total_ml: float
