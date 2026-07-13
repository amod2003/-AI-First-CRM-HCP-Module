from datetime import date, timedelta
from typing import Literal
from uuid import UUID

from langchain_core.messages import HumanMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.llm import get_summary_llm
from app.agent.resolve import resolve_hcp_by_name
from app.services import hcp_service


class SummarizeHcpHistoryArgs(BaseModel):
    hcp_name: str = Field(description="Name of the HCP to summarize, e.g. 'Dr. Okafor'.")
    period: Literal["last_quarter", "all"] = Field(
        default="all", description="Time window to summarize: the last 90 days, or the full history."
    )


def _build_prompt(hcp_name: str, interactions: list) -> str:
    lines = [
        f"- {i.date} ({i.interaction_type.value}, sentiment: {i.sentiment.value}): "
        f"{i.topics_discussed or 'no topics recorded'}. Outcomes: {i.outcomes or 'none noted'}."
        for i in interactions
    ]
    history = "\n".join(lines) if lines else "No interactions recorded in this period."
    return (
        "You are a pharma CRM assistant preparing a quarterly business review (QBR) summary "
        f"for the field rep's manager about their engagement with {hcp_name}. Given the "
        "interaction history below, write a concise narrative (4-6 sentences) covering: "
        "the engagement trend, sentiment trajectory, key topics/products discussed, and any "
        "open follow-ups. Be factual and only use information given.\n\n"
        f"Interaction history:\n{history}"
    )


def make_summarize_hcp_history_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(hcp_name: str, period: str = "all") -> dict:
        hcp = await resolve_hcp_by_name(db, hcp_name)
        if hcp is None:
            return {"status": "not_found", "message": f"I couldn't find an HCP matching '{hcp_name}'."}

        interactions = await hcp_service.get_hcp_interactions(db, hcp.id)
        if period == "last_quarter":
            cutoff = date.today() - timedelta(days=90)
            interactions = [i for i in interactions if i.date >= cutoff]

        if not interactions:
            return {
                "status": "no_data",
                "message": f"No interactions recorded for {hcp.name} in the selected period.",
            }

        prompt = _build_prompt(hcp.name, interactions)
        response = await get_summary_llm().ainvoke([HumanMessage(content=prompt)])

        sentiments = [i.sentiment.value for i in interactions]
        return {
            "status": "ok",
            "hcp_name": hcp.name,
            "period": period,
            "summary": str(response.content).strip(),
            "stats": {
                "total_interactions": len(interactions),
                "positive": sentiments.count("positive"),
                "neutral": sentiments.count("neutral"),
                "negative": sentiments.count("negative"),
            },
        }

    return StructuredTool.from_function(
        coroutine=_run,
        name="summarize_hcp_history",
        description=(
            "Generate a QBR-style narrative summary of a rep's engagement history with an HCP "
            "over the last quarter or all time, using a larger model for higher-quality "
            "synthesis. Use this for 'summarize my history with Dr. X' style requests."
        ),
        args_schema=SummarizeHcpHistoryArgs,
    )
