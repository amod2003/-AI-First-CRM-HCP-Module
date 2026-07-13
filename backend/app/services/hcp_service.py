import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.hcp import Hcp
from app.models.interaction import Interaction
from app.models.material import InteractionMaterial


async def list_hcps(db: AsyncSession, search: str | None = None) -> list[Hcp]:
    stmt = select(Hcp).order_by(Hcp.name)
    if search:
        stmt = stmt.where(Hcp.name.ilike(f"%{search}%"))
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_hcp(db: AsyncSession, hcp_id: uuid.UUID) -> Hcp | None:
    return await db.get(Hcp, hcp_id)


async def get_hcp_interactions(db: AsyncSession, hcp_id: uuid.UUID) -> list[Interaction]:
    stmt = (
        select(Interaction)
        .where(Interaction.hcp_id == hcp_id)
        .options(
            selectinload(Interaction.hcp),
            selectinload(Interaction.material_links).selectinload(InteractionMaterial.material),
        )
        .order_by(Interaction.date.desc(), Interaction.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
