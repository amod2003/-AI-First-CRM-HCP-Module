import uuid

from pydantic import BaseModel, ConfigDict

from app.models.material import MaterialType


class MaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    type: MaterialType
    category: str | None = None
    description: str | None = None


class MaterialUsage(BaseModel):
    material_id: uuid.UUID
    quantity: int | None = None
