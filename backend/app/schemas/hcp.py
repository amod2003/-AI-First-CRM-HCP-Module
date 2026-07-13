import uuid

from pydantic import BaseModel, ConfigDict

from app.models.hcp import HcpTier


class HcpSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    specialty: str
    institution: str
    tier: HcpTier


class HcpRead(HcpSummary):
    email: str | None = None
    phone: str | None = None
