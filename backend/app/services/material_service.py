from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.material import Material, MaterialType


async def list_materials(
    db: AsyncSession, search: str | None = None, type_: MaterialType | None = None
) -> list[Material]:
    stmt = select(Material).order_by(Material.name)
    if search:
        stmt = stmt.where(Material.name.ilike(f"%{search}%"))
    if type_:
        stmt = stmt.where(Material.type == type_)
    result = await db.execute(stmt)
    return list(result.scalars().all())
