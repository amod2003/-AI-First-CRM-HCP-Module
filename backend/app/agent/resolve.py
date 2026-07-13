import difflib

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.hcp import Hcp
from app.models.material import Material


async def resolve_hcp_by_name(db: AsyncSession, name: str) -> Hcp | None:
    """Best-effort fuzzy match of a free-text HCP name (e.g. 'Dr. Smith') to a seeded HCP row."""
    result = await db.execute(select(Hcp))
    hcps = list(result.scalars().all())
    if not hcps:
        return None

    by_name = {h.name: h for h in hcps}
    close = difflib.get_close_matches(name, by_name.keys(), n=1, cutoff=0.45)
    if close:
        return by_name[close[0]]

    lowered = name.strip().lower()
    for hcp in hcps:
        if lowered in hcp.name.lower() or hcp.name.lower() in lowered:
            return hcp

    return None


async def resolve_material_by_name(db: AsyncSession, name: str) -> Material | None:
    """Best-effort fuzzy match of a free-text material/sample name to a seeded catalog row."""
    result = await db.execute(select(Material))
    materials = list(result.scalars().all())
    if not materials:
        return None

    by_name = {m.name: m for m in materials}
    close = difflib.get_close_matches(name, by_name.keys(), n=1, cutoff=0.4)
    if close:
        return by_name[close[0]]

    lowered = name.strip().lower()
    for material in materials:
        if lowered in material.name.lower() or material.name.lower() in lowered:
            return material

    return None
