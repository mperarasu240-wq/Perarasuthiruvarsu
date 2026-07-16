import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.donor import BloodGroup


class InventoryStatus(str, enum.Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    EXPIRED = "expired"
    USED = "used"


class BloodInventory(Base):
    __tablename__ = "blood_inventory"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    blood_group: Mapped[BloodGroup] = mapped_column(Enum(BloodGroup), nullable=False)
    quantity_ml: Mapped[float] = mapped_column(Float, nullable=False)
    donation_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("donations.id"))
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[InventoryStatus] = mapped_column(Enum(InventoryStatus), default=InventoryStatus.AVAILABLE)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    donation = relationship("Donation", back_populates="inventory")
