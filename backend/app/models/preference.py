from datetime import date

from sqlalchemy import Date, ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TravelPreference(Base):
    __tablename__ = "travel_preferences"
    __table_args__ = (UniqueConstraint("participant_id", name="uq_preferences_participant_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"), nullable=False
    )
    budget_min: Mapped[int | None] = mapped_column(nullable=True)
    budget_max: Mapped[int | None] = mapped_column(nullable=True)
    available_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    available_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    unavailable_dates: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    preferred_destinations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    activities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    excluded_destinations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    required_accommodation_tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    excluded_transport_modes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    accommodation: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    transportation: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    dealbreakers: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    participant: Mapped["Participant"] = relationship(back_populates="preferences")
