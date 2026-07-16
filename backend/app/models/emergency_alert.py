import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AlertType(str, enum.Enum):
    SMS = "sms"
    APP = "app"


class AlertStatus(str, enum.Enum):
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"


class EmergencyAlert(Base):
    __tablename__ = "emergency_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    request_id: Mapped[int] = mapped_column(Integer, ForeignKey("blood_requests.id"), nullable=False)
    donor_id: Mapped[int] = mapped_column(Integer, ForeignKey("donors.id"), nullable=False)
    alert_type: Mapped[AlertType] = mapped_column(Enum(AlertType), nullable=False)
    alert_status: Mapped[AlertStatus] = mapped_column(Enum(AlertStatus), default=AlertStatus.SENT)
    sent_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    message: Mapped[str | None] = mapped_column(Text)

    blood_request = relationship("BloodRequest", back_populates="emergency_alerts")
    donor = relationship("Donor", back_populates="emergency_alerts")
    response = relationship("DonorResponse", back_populates="alert", uselist=False)
