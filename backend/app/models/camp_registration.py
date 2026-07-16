import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RegistrationStatus(str, enum.Enum):
    REGISTERED = "registered"
    ATTENDED = "attended"
    NO_SHOW = "no_show"


class CampRegistration(Base):
    __tablename__ = "camp_registrations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    camp_id: Mapped[int] = mapped_column(Integer, ForeignKey("blood_camps.id"), nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    registration_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[RegistrationStatus] = mapped_column(Enum(RegistrationStatus), default=RegistrationStatus.REGISTERED)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    camp = relationship("BloodCamp", back_populates="registrations")
    donor = relationship("Donor", back_populates="camp_registrations")
