import enum
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import pg_enum


class MaterialType(str, enum.Enum):
    MATERIAL = "material"
    SAMPLE = "sample"


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    type: Mapped[MaterialType] = mapped_column(pg_enum(MaterialType, "material_type"), nullable=False)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    interaction_links: Mapped[list["InteractionMaterial"]] = relationship(back_populates="material")


class InteractionMaterial(Base):
    __tablename__ = "interaction_materials"

    interaction_id: Mapped[int] = mapped_column(ForeignKey("interactions.id"), primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("materials.id"), primary_key=True)
    quantity: Mapped[int | None] = mapped_column(nullable=True)

    material: Mapped["Material"] = relationship(back_populates="interaction_links")
