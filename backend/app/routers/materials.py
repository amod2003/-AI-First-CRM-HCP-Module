from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.material import MaterialType
from app.schemas.material import MaterialRead
from app.services import material_service

router = APIRouter(prefix="/materials", tags=["materials"])


@router.get("", response_model=list[MaterialRead])
async def search_materials(
    search: str | None = None,
    type: MaterialType | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await material_service.list_materials(db, search=search, type_=type)
