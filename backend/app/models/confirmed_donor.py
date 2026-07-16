import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ConfirmedDonorStatus(str, enum.Enum):
    CONFIRMED = "confirmed"
    ON_THE_WAY = "on_the_way"
    ARRIVED = "arrived"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ConfirmedDonor(Base):
    __tablename__ = "confirmed_donors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_id: Mapped[int] = mapped_column(Integer, ForeignKey("blood_requests.id"), nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    donation_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("donations.id"))
    status: Mapped[ConfirmedDonorStatus] = mapped_column(Enum(ConfirmedDonorStatus), default=ConfirmedDonorStatus.CONFIRMED)
    confirmed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    blood_request = relationship("BloodRequest", back_populates="confirmed_donors")
    donor = relationship("Donor", back_populates="confirmed_donors")
    donation = relationship("Donation", back_populates="confirmed_donor")
