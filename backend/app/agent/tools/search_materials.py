from typing import Literal
from uuid import UUID

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.material import MaterialType
from app.schemas.material import MaterialRead
from app.services import material_service


class SearchMaterialsArgs(BaseModel):
    query: str = Field(description="Search text to match against material/sample names, e.g. 'OncoBoost'.")
    type: Literal["material", "sample"] | None = Field(
        default=None, description="Restrict results to materials or samples only, if the rep specified."
    )


def make_search_materials_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(query: str, type: str | None = None) -> dict:
        material_type = MaterialType(type) if type else None
        materials = await material_service.list_materials(db, search=query, type_=material_type)
        return {
            "status": "found" if materials else "not_found",
            "materials": [MaterialRead.model_validate(m).model_dump(mode="json") for m in materials],
        }

    return StructuredTool.from_function(
        coroutine=_run,
        name="search_materials",
        description=(
            "Search the marketing materials and sample catalog by name, optionally filtered to "
            "materials or samples only. Use this to answer 'what samples do we have for X?' or "
            "to resolve a material name mentioned elsewhere."
        ),
        args_schema=SearchMaterialsArgs,
    )
