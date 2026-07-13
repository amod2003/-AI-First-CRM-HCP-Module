from datetime import date
from uuid import UUID

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.resolve import resolve_hcp_by_name
from app.models.hcp import HcpTier
from app.models.interaction import Sentiment
from app.services import interaction_service


class SuggestNextBestActionArgs(BaseModel):
    hcp_name: str = Field(description="Name of the HCP to suggest next steps for, e.g. 'Dr. Patel'.")


def _build_suggestions(hcp_tier: HcpTier, last_interaction) -> list[dict]:
    suggestions: list[dict] = []

    if last_interaction is None:
        return [{"action": "Schedule an initial meeting", "rationale": "No prior interactions on record."}]

    days_since = (date.today() - last_interaction.date).days

    if last_interaction.sentiment == Sentiment.NEGATIVE:
        suggestions.append(
            {
                "action": "Address concerns before further outreach",
                "rationale": f"Last interaction sentiment was negative. Outcomes noted: "
                f"{last_interaction.outcomes or 'none recorded'}.",
            }
        )

    if last_interaction.follow_up_actions:
        suggestions.append(
            {
                "action": f"Complete pending follow-up: {last_interaction.follow_up_actions}",
                "rationale": "An open follow-up action was logged on the last interaction.",
            }
        )

    if days_since > 30:
        suggestions.append(
            {
                "action": "Schedule a follow-up meeting",
                "rationale": f"It has been {days_since} days since the last interaction.",
            }
        )

    if hcp_tier == HcpTier.A and last_interaction.sentiment == Sentiment.POSITIVE:
        suggestions.append(
            {
                "action": "Consider inviting to advisory board",
                "rationale": "Tier A HCP with consistently positive engagement.",
            }
        )

    if not suggestions:
        suggestions.append(
            {
                "action": "Continue regular cadence",
                "rationale": "No urgent signals — maintain the current follow-up schedule.",
            }
        )

    return suggestions[:3]


def make_suggest_next_best_action_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(hcp_name: str) -> dict:
        hcp = await resolve_hcp_by_name(db, hcp_name)
        if hcp is None:
            return {"status": "not_found", "message": f"I couldn't find an HCP matching '{hcp_name}'."}

        last_interaction = await interaction_service.get_most_recent_interaction(db, hcp.id, rep_id)
        suggestions = _build_suggestions(hcp.tier, last_interaction)

        return {"status": "ok", "hcp_name": hcp.name, "suggestions": suggestions}

    return StructuredTool.from_function(
        coroutine=_run,
        name="suggest_next_best_action",
        description=(
            "Suggest 1-3 ranked next-best-action follow-ups for an HCP, based on their tier, "
            "most recent interaction sentiment, open follow-ups, and time since last contact. "
            "Use this to answer 'what should I do next with Dr. X?'."
        ),
        args_schema=SuggestNextBestActionArgs,
    )
