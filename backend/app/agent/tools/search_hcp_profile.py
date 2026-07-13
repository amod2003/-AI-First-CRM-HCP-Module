from uuid import UUID

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.resolve import resolve_hcp_by_name
from app.schemas.hcp import HcpRead
from app.services import hcp_service


class SearchHcpProfileArgs(BaseModel):
    hcp_name: str = Field(description="Name of the HCP to look up, e.g. 'Dr. Sharma'.")


def make_search_hcp_profile_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(hcp_name: str) -> dict:
        hcp = await resolve_hcp_by_name(db, hcp_name)
        if hcp is None:
            return {"status": "not_found", "message": f"I couldn't find an HCP matching '{hcp_name}'."}

        interactions = await hcp_service.get_hcp_interactions(db, hcp.id)
        materials_shared = sum(len(i.material_links) for i in interactions)
        last = interactions[0] if interactions else None

        return {
            "status": "found",
            "hcp": HcpRead.model_validate(hcp).model_dump(mode="json"),
            "total_interactions": len(interactions),
            "last_interaction_date": str(last.date) if last else None,
            "last_sentiment": last.sentiment.value if last else None,
            "total_materials_shared": materials_shared,
        }

    return StructuredTool.from_function(
        coroutine=_run,
        name="search_hcp_profile",
        description=(
            "Look up an HCP's profile and interaction history summary — total interactions, "
            "most recent visit date/sentiment, and materials shared. Use this to answer "
            "questions like 'what do we know about Dr. Sharma?'."
        ),
        args_schema=SearchHcpProfileArgs,
    )
