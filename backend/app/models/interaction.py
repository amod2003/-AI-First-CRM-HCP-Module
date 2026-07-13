import enum
import uuid
from datetime import date as date_type
from datetime import datetime
from datetime import time as time_type

from sqlalchemy import ARRAY, Date, DateTime, ForeignKey, String, Text, Time, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import pg_enum


class InteractionType(str, enum.Enum):
    MEETING = "meeting"
    CALL = "call"
    EMAIL = "email"
    CONFERENCE = "conference"
    VIRTUAL = "virtual"


class Sentiment(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class InteractionSource(str, enum.Enum):
    FORM = "form"
    CHAT = "chat"


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hcp_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("hcps.id"), nullable=False)
    rep_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("reps.id"), nullable=False)

    interaction_type: Mapped[InteractionType] = mapped_column(
        pg_enum(InteractionType, "interaction_type"), nullable=False
    )
    date: Mapped[date_type] = mapped_column(Date, nullable=False)
    time: Mapped[time_type | None] = mapped_column(Time, nullable=True)
    attendees: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    topics_discussed: Mapped[str | None] = mapped_column(Text, nullable=True)
    sentiment: Mapped[Sentiment] = mapped_column(pg_enum(Sentiment, "sentiment"), default=Sentiment.NEUTRAL)
    outcomes: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_actions: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_suggested_follow_ups: Mapped[list[str]] = mapped_column(JSON, default=list)

    source: Mapped[InteractionSource] = mapped_column(
        pg_enum(InteractionSource, "interaction_source"), default=InteractionSource.FORM
    )
    raw_chat_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    hcp: Mapped["Hcp"] = relationship(back_populates="interactions")
    rep: Mapped["Rep"] = relationship(back_populates="interactions")
    material_links: Mapped[list["InteractionMaterial"]] = relationship(
        backref="interaction", cascade="all, delete-orphan"
    )
