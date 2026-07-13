import asyncio

from sqlalchemy import select

from app.db.session import async_session_factory
from app.models.hcp import Hcp
from app.models.interaction import Interaction
from app.models.material import InteractionMaterial, Material
from app.models.rep import Rep
from app.seed.seed_data import HCPS, INTERACTIONS, MATERIALS, REPS, material_id


async def _already_seeded(db) -> bool:
    result = await db.execute(select(Rep.id).limit(1))
    return result.scalar_one_or_none() is not None


async def seed() -> None:
    async with async_session_factory() as db:
        if await _already_seeded(db):
            print("Seed data already present — skipping.")
            return

        for rep in REPS:
            db.add(Rep(**rep))

        for hcp in HCPS:
            db.add(Hcp(**hcp))

        for material in MATERIALS:
            db.add(Material(**material))

        await db.flush()

        for interaction in INTERACTIONS:
            materials = interaction.pop("materials")
            db.add(Interaction(**interaction))
            for slug, quantity in materials:
                db.add(
                    InteractionMaterial(
                        interaction_id=interaction["id"],
                        material_id=material_id(slug),
                        quantity=quantity,
                    )
                )

        await db.commit()
        print(f"Seeded {len(REPS)} reps, {len(HCPS)} HCPs, {len(MATERIALS)} materials, {len(INTERACTIONS)} interactions.")


if __name__ == "__main__":
    asyncio.run(seed())
