import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.donor import BloodGroup


class DonationStatus(str, enum.Enum):
    PENDING = "pending"
    ON_THE_WAY = "on_the_way"
    COMPLETED = "completed"
    REJECTED = "rejected"


class Donation(Base):
    __tablename__ = "donations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    request_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("blood_requests.id"))
    blood_group: Mapped[BloodGroup] = mapped_column(Enum(BloodGroup), nullable=False)
    quantity_ml: Mapped[float] = mapped_column(Float, default=450.0)
    donation_date: Mapped[date | None] = mapped_column(Date)
    camp_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("blood_camps.id"))
    status: Mapped[DonationStatus] = mapped_column(Enum(DonationStatus), default=DonationStatus.PENDING)
    hemoglobin_level: Mapped[float | None] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    donor = relationship("Donor", back_populates="donations")
    inventory = relationship("BloodInventory", back_populates="donation", uselist=False)
    blood_request = relationship("BloodRequest", back_populates="donations")
    camp = relationship("BloodCamp", back_populates="donations")
    confirmed_donor = relationship("ConfirmedDonor", back_populates="donation", uselist=False)
