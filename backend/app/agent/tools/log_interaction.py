from datetime import date as date_type
from datetime import time as time_type
from typing import Literal
from uuid import UUID

from langchain_core.messages import HumanMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.llm import get_primary_llm
from app.agent.resolve import resolve_hcp_by_name, resolve_material_by_name
from app.models.interaction import InteractionSource
from app.schemas.interaction import InteractionCreate, InteractionRead, MaterialUsage
from app.services import interaction_service


class LogInteractionArgs(BaseModel):
    hcp_name: str = Field(description="Name of the HCP the rep interacted with, e.g. 'Dr. Sharma'.")
    interaction_type: Literal["meeting", "call", "email", "conference", "virtual"] = Field(
        default="meeting", description="How the interaction took place."
    )
    date: str | None = Field(
        default=None, description="Date of the interaction as YYYY-MM-DD, if mentioned. Omit to default to today."
    )
    time: str | None = Field(
        default=None, description="Time of the interaction as HH:MM (24h), if mentioned."
    )
    attendees: list[str] | str = Field(
        default_factory=list, description="Names of people present, if mentioned."
    )
    topics_discussed: str = Field(description="A concise summary of what was discussed during the interaction.")
    materials_mentioned: list[str] | str = Field(
        default_factory=list,
        description="Names of any materials or samples shared/distributed, e.g. 'OncoBoost brochure'.",
    )
    sentiment: Literal["positive", "neutral", "negative"] = Field(
        default="neutral", description="The HCP's observed or inferred sentiment during the interaction."
    )
    outcomes: str | None = Field(default=None, description="Key outcomes or agreements reached, if any.")
    follow_up_actions: str | None = Field(default=None, description="Any next steps explicitly mentioned by the rep.")
    raw_text: str = Field(description="The rep's original free-text description of the interaction, verbatim.")

    @field_validator("attendees", "materials_mentioned", mode="before")
    @classmethod
    def _coerce_list(cls, value: list[str] | str | None) -> list[str]:
        # Smaller tool-calling models sometimes emit a single string instead of an array for
        # list-typed args (observed with llama-3.1-8b-instant via Groq); the schema stays
        # permissive (list[str] | str) so Groq's own schema validation doesn't reject the call,
        # and this normalizes whatever comes back into a real list.
        if value is None:
            return []
        if isinstance(value, str):
            return [part.strip() for part in value.split(",") if part.strip()]
        return value


async def _suggest_follow_ups(args: LogInteractionArgs) -> list[str]:
    prompt = (
        "You are a pharma CRM assistant. Given this HCP interaction, suggest 2-3 short, "
        "actionable follow-up steps for the field rep. Reply with one suggestion per line, "
        "no numbering, no extra commentary.\n\n"
        f"Interaction type: {args.interaction_type}\n"
        f"Topics discussed: {args.topics_discussed}\n"
        f"Sentiment: {args.sentiment}\n"
        f"Outcomes: {args.outcomes or 'none noted'}\n"
    )
    try:
        response = await get_primary_llm().ainvoke([HumanMessage(content=prompt)])
        lines = [line.strip("-* \t") for line in str(response.content).splitlines() if line.strip()]
        return lines[:3]
    except Exception:
        return []


def make_log_interaction_tool(db: AsyncSession, rep_id: UUID) -> StructuredTool:
    async def _run(
        hcp_name: str,
        topics_discussed: str,
        raw_text: str,
        interaction_type: str = "meeting",
        date: str | None = None,
        time: str | None = None,
        attendees: list[str] | None = None,
        materials_mentioned: list[str] | None = None,
        sentiment: str = "neutral",
        outcomes: str | None = None,
        follow_up_actions: str | None = None,
    ) -> dict:
        args = LogInteractionArgs(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            date=date,
            time=time,
            attendees=attendees or [],
            topics_discussed=topics_discussed,
            materials_mentioned=materials_mentioned or [],
            sentiment=sentiment,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            raw_text=raw_text,
        )

        hcp = await resolve_hcp_by_name(db, args.hcp_name)
        if hcp is None:
            return {
                "status": "needs_clarification",
                "message": f"I couldn't find an HCP matching '{args.hcp_name}'. Could you confirm the full name?",
            }

        material_usages: list[MaterialUsage] = []
        unresolved: list[str] = []
        for material_name in args.materials_mentioned:
            material = await resolve_material_by_name(db, material_name)
            if material:
                material_usages.append(MaterialUsage(material_id=material.id, quantity=None))
            else:
                unresolved.append(material_name)

        interaction_date: date_type = date_type.fromisoformat(args.date) if args.date else date_type.today()
        interaction_time: time_type | None = time_type.fromisoformat(args.time) if args.time else None

        suggested_follow_ups = await _suggest_follow_ups(args)

        create_data = InteractionCreate(
            hcp_id=hcp.id,
            rep_id=rep_id,
            interaction_type=args.interaction_type,
            date=interaction_date,
            time=interaction_time,
            attendees=args.attendees or [hcp.name],
            topics_discussed=args.topics_discussed,
            materials=material_usages,
            sentiment=args.sentiment,
            outcomes=args.outcomes,
            follow_up_actions=args.follow_up_actions,
            ai_suggested_follow_ups=suggested_follow_ups,
            source=InteractionSource.CHAT,
            raw_chat_text=args.raw_text,
        )
        interaction = await interaction_service.create_interaction(db, create_data)

        return {
            "status": "created",
            "interaction": InteractionRead.model_validate(interaction).model_dump(mode="json"),
            "unresolved_materials": unresolved,
        }

    return StructuredTool.from_function(
        coroutine=_run,
        name="log_interaction",
        description=(
            "Log a new HCP interaction from the rep's natural-language description. Extracts "
            "the HCP, topics, materials/samples, sentiment, and outcomes, then persists the "
            "record. Use this whenever the rep describes a visit, call, or meeting they just had."
        ),
        args_schema=LogInteractionArgs,
    )
