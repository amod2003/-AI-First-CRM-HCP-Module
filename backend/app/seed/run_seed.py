import argparse
import asyncio

from sqlalchemy import select, text

from app.db.session import async_session_factory
from app.models.hcp import Hcp
from app.models.interaction import Interaction
from app.models.material import InteractionMaterial, Material
from app.models.rep import Rep
from app.seed.seed_data import HCPS, INTERACTIONS, MATERIALS, REPS


async def _already_seeded(db) -> bool:
    result = await db.execute(select(Rep.id).limit(1))
    return result.scalar_one_or_none() is not None


async def _reset(db) -> None:
    # TRUNCATE ... RESTART IDENTITY resets the auto-increment sequences back to 1, so a
    # reseed after --reset always starts clean instead of continuing from wherever the
    # sequence had gotten to (DELETE alone doesn't reset sequences in Postgres). CASCADE
    # handles the FK-dependent tables in one statement.
    await db.execute(
        text(
            "TRUNCATE TABLE chat_messages, interaction_materials, interactions, "
            "materials, hcps, reps RESTART IDENTITY CASCADE"
        )
    )
    await db.commit()


async def seed(reset: bool = False) -> None:
    async with async_session_factory() as db:
        if reset:
            print("Resetting demo data...")
            await _reset(db)
        elif await _already_seeded(db):
            print("Seed data already present — skipping (use --reset to reseed).")
            return

        rep = Rep(**REPS[0])
        db.add(rep)

        hcps_by_slug: dict[str, Hcp] = {}
        for hcp_data in HCPS:
            slug = hcp_data["slug"]
            hcp = Hcp(**{k: v for k, v in hcp_data.items() if k != "slug"})
            db.add(hcp)
            hcps_by_slug[slug] = hcp

        materials_by_slug: dict[str, Material] = {}
        for material_data in MATERIALS:
            slug = material_data["slug"]
            material = Material(**{k: v for k, v in material_data.items() if k != "slug"})
            db.add(material)
            materials_by_slug[slug] = material

        # Flush so the database assigns real (sequential) ids to rep/hcps/materials before
        # interactions reference them by foreign key.
        await db.flush()

        for interaction_data in INTERACTIONS:
            data = dict(interaction_data)
            hcp_slug = data.pop("hcp_slug")
            materials = data.pop("materials")

            interaction = Interaction(
                hcp_id=hcps_by_slug[hcp_slug].id,
                rep_id=rep.id,
                **data,
            )
            db.add(interaction)
            await db.flush()

            for material_slug, quantity in materials:
                db.add(
                    InteractionMaterial(
                        interaction_id=interaction.id,
                        material_id=materials_by_slug[material_slug].id,
                        quantity=quantity,
                    )
                )

        await db.commit()
        print(
            f"Seeded {len(REPS)} reps, {len(HCPS)} HCPs, {len(MATERIALS)} materials, "
            f"{len(INTERACTIONS)} interactions."
        )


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
