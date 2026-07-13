import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.interaction import Interaction
from app.models.material import InteractionMaterial
from app.schemas.interaction import InteractionCreate, InteractionUpdate

_EAGER_LOAD_OPTIONS = (
    selectinload(Interaction.hcp),
    selectinload(Interaction.material_links).selectinload(InteractionMaterial.material),
)


async def _get_loaded(db: AsyncSession, interaction_id: uuid.UUID) -> Interaction | None:
    stmt = (
        select(Interaction)
        .where(Interaction.id == interaction_id)
        .options(*_EAGER_LOAD_OPTIONS)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_interaction(db: AsyncSession, data: InteractionCreate) -> Interaction:
    payload = data.model_dump(exclude={"materials"})
    interaction = Interaction(id=uuid.uuid4(), **payload)
    db.add(interaction)
    await db.flush()

    for usage in data.materials:
        db.add(
            InteractionMaterial(
                interaction_id=interaction.id,
                material_id=usage.material_id,
                quantity=usage.quantity,
            )
        )

    await db.commit()
    return await _get_loaded(db, interaction.id)


async def get_interaction(db: AsyncSession, interaction_id: uuid.UUID) -> Interaction | None:
    return await _get_loaded(db, interaction_id)


async def list_interactions(
    db: AsyncSession,
    hcp_id: uuid.UUID | None = None,
    rep_id: uuid.UUID | None = None,
) -> list[Interaction]:
    stmt = select(Interaction).options(*_EAGER_LOAD_OPTIONS).order_by(Interaction.date.desc())
    if hcp_id:
        stmt = stmt.where(Interaction.hcp_id == hcp_id)
    if rep_id:
        stmt = stmt.where(Interaction.rep_id == rep_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_interaction(
    db: AsyncSession, interaction_id: uuid.UUID, data: InteractionUpdate
) -> Interaction | None:
    interaction = await db.get(Interaction, interaction_id)
    if interaction is None:
        return None

    updates = data.model_dump(exclude_unset=True, exclude={"materials"})
    for field, value in updates.items():
        setattr(interaction, field, value)

    if data.materials is not None:
        await db.execute(
            delete(InteractionMaterial).where(InteractionMaterial.interaction_id == interaction_id)
        )
        for usage in data.materials:
            db.add(
                InteractionMaterial(
                    interaction_id=interaction_id,
                    material_id=usage.material_id,
                    quantity=usage.quantity,
                )
            )

    await db.commit()
    return await _get_loaded(db, interaction_id)


async def get_most_recent_interaction(
    db: AsyncSession, hcp_id: uuid.UUID, rep_id: uuid.UUID | None = None
) -> Interaction | None:
    stmt = (
        select(Interaction)
        .where(Interaction.hcp_id == hcp_id)
        .options(*_EAGER_LOAD_OPTIONS)
        .order_by(Interaction.date.desc(), Interaction.created_at.desc())
        .limit(1)
    )
    if rep_id:
        stmt = stmt.where(Interaction.rep_id == rep_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
