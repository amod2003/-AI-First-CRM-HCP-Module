import argparse
import asyncio

from sqlalchemy import delete, select

from app.db.session import async_session_factory
from app.models.chat import ChatMessage
from app.models.hcp import Hcp
from app.models.interaction import Interaction
from app.models.material import InteractionMaterial, Material
from app.models.rep import Rep
from app.seed.seed_data import HCPS, INTERACTIONS, MATERIALS, REPS, material_id


async def _already_seeded(db) -> bool:
    result = await db.execute(select(Rep.id).limit(1))
    return result.scalar_one_or_none() is not None


async def _reset(db) -> None:
    # Delete in FK-safe order.
    await db.execute(delete(ChatMessage))
    await db.execute(delete(InteractionMaterial))
    await db.execute(delete(Interaction))
    await db.execute(delete(Material))
    await db.execute(delete(Hcp))
    await db.execute(delete(Rep))
    await db.commit()


async def seed(reset: bool = False) -> None:
    async with async_session_factory() as db:
        if reset:
            print("Resetting demo data...")
            await _reset(db)
        elif await _already_seeded(db):
            print("Seed data already present — skipping (use --reset to reseed).")
            return

        for rep in REPS:
            db.add(Rep(**rep))

        for hcp in HCPS:
            db.add(Hcp(**hcp))

        for material in MATERIALS:
            db.add(Material(**material))

        await db.flush()

        for interaction in INTERACTIONS:
            data = dict(interaction)
            materials = data.pop("materials")
            db.add(Interaction(**data))
            for slug, quantity in materials:
                db.add(
                    InteractionMaterial(
                        interaction_id=data["id"],
                        material_id=material_id(slug),
                        quantity=quantity,
                    )
                )

        await db.commit()
        print(f"Seeded {len(REPS)} reps, {len(HCPS)} HCPs, {len(MATERIALS)} materials, {len(INTERACTIONS)} interactions.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed demo data for the HCP CRM.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Wipe existing reps/HCPs/materials/interactions/chat messages before reseeding "
        "(handy for a clean slate before recording a demo).",
    )
    args = parser.parse_args()
    asyncio.run(seed(reset=args.reset))


if __name__ == "__main__":
    main()
