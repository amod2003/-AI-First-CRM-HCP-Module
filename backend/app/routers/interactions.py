import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.interaction import InteractionCreate, InteractionRead, InteractionUpdate
from app.services import interaction_service

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("", response_model=InteractionRead, status_code=201)
async def create_interaction(data: InteractionCreate, db: AsyncSession = Depends(get_db)):
    return await interaction_service.create_interaction(db, data)


@router.get("/{interaction_id}", response_model=InteractionRead)
async def get_interaction(interaction_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    interaction = await interaction_service.get_interaction(db, interaction_id)
    if interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.get("", response_model=list[InteractionRead])
async def list_interactions(
    hcp_id: uuid.UUID | None = None,
    rep_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await interaction_service.list_interactions(db, hcp_id=hcp_id, rep_id=rep_id)


@router.patch("/{interaction_id}", response_model=InteractionRead)
async def update_interaction(
    interaction_id: uuid.UUID, data: InteractionUpdate, db: AsyncSession = Depends(get_db)
):
    interaction = await interaction_service.update_interaction(db, interaction_id, data)
    if interaction is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction
