from typing import Literal
from uuid import UUID

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.resolve import resolve_hcp_by_name
from app.schemas.interaction import InteractionRead, InteractionUpdate
from app.services import interaction_service


class EditInteractionArgs(BaseModel):
    hcp_name: str | None = Field(
        default=None,
        description="Name of the HCP whose most recent interaction should be edited, e.g. when the "
        "rep says 'my last visit to Dr. Smith'. Ignored if interaction_id is given.",
    )
    interaction_id: str | None = Field(
        default=None, description="Exact interaction id to edit, if already known from prior context."
    )
    sentiment: Literal["positive", "neutral", "negative"] | None = Field(
        default=None, description="New sentiment value, if the rep wants to change it."
    )
    topics_discussed: str | None = Field(default=None, description="Updated topics discussed, if changed.")
    outcomes: str | None = Field(default=None, description="Updated outcomes, if changed.")
    follow_up_actions: str | None = Field(default=None, description="Updated follow-up actions, if changed.")


def make_edit_interaction_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(
        hcp_name: str | None = None,
        interaction_id: str | None = None,
        sentiment: str | None = None,
        topics_discussed: str | None = None,
        outcomes: str | None = None,
        follow_up_actions: str | None = None,
    ) -> dict:
        args = EditInteractionArgs(
            hcp_name=hcp_name,
            interaction_id=interaction_id,
            sentiment=sentiment,
            topics_discussed=topics_discussed,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
        )

        if args.interaction_id:
            target = await interaction_service.get_interaction(db, UUID(args.interaction_id))
        elif args.hcp_name:
            hcp = await resolve_hcp_by_name(db, args.hcp_name)
            if hcp is None:
                return {
                    "status": "needs_clarification",
                    "message": f"I couldn't find an HCP matching '{args.hcp_name}'.",
                }
            target = await interaction_service.get_most_recent_interaction(db, hcp.id, rep_id)
        else:
            return {
                "status": "needs_clarification",
                "message": "Which interaction should I edit? Please name the HCP or interaction.",
            }

        if target is None:
            return {"status": "not_found", "message": "I couldn't find a matching interaction to edit."}

        updates = {
            field: value
            for field, value in {
                "sentiment": args.sentiment,
                "topics_discussed": args.topics_discussed,
                "outcomes": args.outcomes,
                "follow_up_actions": args.follow_up_actions,
            }.items()
            if value is not None
        }
        if not updates:
            return {"status": "no_changes", "message": "No fields were specified to update."}

        before = {field: getattr(target, field) for field in updates}
        updated = await interaction_service.update_interaction(db, target.id, InteractionUpdate(**updates))

        return {
            "status": "updated",
            "interaction": InteractionRead.model_validate(updated).model_dump(mode="json"),
            "diff": {field: {"before": str(before[field]), "after": str(value)} for field, value in updates.items()},
        }

    return StructuredTool.from_function(
        coroutine=_run,
        name="edit_interaction",
        description=(
            "Modify a previously logged HCP interaction — e.g. changing the sentiment, outcomes, "
            "topics, or follow-up actions on the rep's last visit to a given HCP, or on a specific "
            "interaction id. Returns a diff of what changed."
        ),
        args_schema=EditInteractionArgs,
    )
