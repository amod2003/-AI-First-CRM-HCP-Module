import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.hcp import HcpRead
from app.schemas.interaction import InteractionRead
from app.services import hcp_service

router = APIRouter(prefix="/hcps", tags=["hcps"])


@router.get("", response_model=list[HcpRead])
async def search_hcps(search: str | None = None, db: AsyncSession = Depends(get_db)):
    return await hcp_service.list_hcps(db, search=search)


@router.get("/{hcp_id}", response_model=HcpRead)
async def get_hcp(hcp_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    hcp = await hcp_service.get_hcp(db, hcp_id)
    if hcp is None:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.get("/{hcp_id}/interactions", response_model=list[InteractionRead])
async def get_hcp_interactions(hcp_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    hcp = await hcp_service.get_hcp(db, hcp_id)
    if hcp is None:
        raise HTTPException(status_code=404, detail="HCP not found")
    return await hcp_service.get_hcp_interactions(db, hcp_id)
