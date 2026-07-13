import uuid
from datetime import date as date_type
from datetime import time as time_type

from pydantic import BaseModel, ConfigDict, Field

from app.models.interaction import InteractionSource, InteractionType, Sentiment
from app.schemas.hcp import HcpSummary
from app.schemas.material import MaterialRead, MaterialUsage


class InteractionMaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    material: MaterialRead
    quantity: int | None = None


class InteractionCreate(BaseModel):
    hcp_id: uuid.UUID
    rep_id: uuid.UUID
    interaction_type: InteractionType
    date: date_type
    time: time_type | None = None
    attendees: list[str] = []
    topics_discussed: str | None = None
    materials: list[MaterialUsage] = []
    sentiment: Sentiment = Sentiment.NEUTRAL
    outcomes: str | None = None
    follow_up_actions: str | None = None
    ai_suggested_follow_ups: list[str] = []
    source: InteractionSource = InteractionSource.FORM
    raw_chat_text: str | None = None


class InteractionUpdate(BaseModel):
    interaction_type: InteractionType | None = None
    date: date_type | None = None
    time: time_type | None = None
    attendees: list[str] | None = None
    topics_discussed: str | None = None
    materials: list[MaterialUsage] | None = None
    sentiment: Sentiment | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None
    ai_suggested_follow_ups: list[str] | None = None


class InteractionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    hcp: HcpSummary
    rep_id: uuid.UUID
    interaction_type: InteractionType
    date: date_type
    time: time_type | None = None
    attendees: list[str]
    topics_discussed: str | None = None
    materials: list[InteractionMaterialRead] = Field(default=[], validation_alias="material_links")
    sentiment: Sentiment
    outcomes: str | None = None
    follow_up_actions: str | None = None
    ai_suggested_follow_ups: list[str] = []
    source: InteractionSource
    raw_chat_text: str | None = None
