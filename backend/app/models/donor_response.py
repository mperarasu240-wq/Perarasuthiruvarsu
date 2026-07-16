import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ResponseChoice(str, enum.Enum):
    ACCEPTED = "accepted"
    DECLINED = "declined"
    NO_RESPONSE = "no_response"


class DonorResponse(Base):
    __tablename__ = "donor_responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    alert_id: Mapped[int] = mapped_column(Integer, ForeignKey("emergency_alerts.id"), nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    response: Mapped[ResponseChoice] = mapped_column(Enum(ResponseChoice), default=ResponseChoice.NO_RESPONSE)
    response_time: Mapped[datetime | None] = mapped_column(DateTime)
    estimated_arrival_minutes: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    alert = relationship("EmergencyAlert", back_populates="response")
    donor = relationship("Donor", back_populates="responses")
