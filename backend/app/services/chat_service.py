import json
import uuid

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.graph import build_graph
from app.agent.tools import build_tools
from app.models.chat import ChatMessage, ChatRole
from app.schemas.chat import ChatResponse, ToolCallResult


async def get_history(db: AsyncSession, session_id: uuid.UUID) -> list[ChatMessage]:
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


def _to_langchain_messages(history: list[ChatMessage]) -> list[BaseMessage]:
    messages: list[BaseMessage] = []
    for row in history:
        if row.role == ChatRole.USER:
            messages.append(HumanMessage(content=row.content))
        elif row.role == ChatRole.ASSISTANT:
            messages.append(AIMessage(content=row.content))
        # Persisted "tool" rows are not replayed as LangChain ToolMessages — those must be
        # paired with a matching tool_call_id on the preceding AIMessage, which we don't
        # reconstruct across turns. The assistant's own text reply already summarizes them.
    return messages


async def run_chat_turn(
    db: AsyncSession, session_id: uuid.UUID, rep_id: uuid.UUID, message: str
) -> ChatResponse:
    history = await get_history(db, session_id)
    prior_messages = _to_langchain_messages(history)

    db.add(ChatMessage(session_id=session_id, role=ChatRole.USER, content=message))
    await db.flush()

    tools = build_tools(db, rep_id)
    graph = build_graph(tools)

    result = await graph.ainvoke({"messages": [*prior_messages, HumanMessage(content=message)]})
    result_messages: list[BaseMessage] = result["messages"]

    ai_messages = [m for m in result_messages if isinstance(m, AIMessage)]
    tool_messages = [m for m in result_messages if isinstance(m, ToolMessage)]

    call_args_by_id: dict[str, dict] = {}
    for ai in ai_messages:
        for call in ai.tool_calls or []:
            call_args_by_id[call["id"]] = call

    tool_calls: list[ToolCallResult] = []
    interaction_payload: dict | None = None

    for tm in tool_messages:
        call = call_args_by_id.get(tm.tool_call_id, {})
        try:
            output = json.loads(tm.content) if isinstance(tm.content, str) else tm.content
        except (json.JSONDecodeError, TypeError):
            output = {"raw": str(tm.content)}
        if not isinstance(output, dict):
            output = {"result": output}

        tool_name = tm.name or "unknown"
        tool_calls.append(ToolCallResult(tool_name=tool_name, input=call.get("args", {}), output=output))
        db.add(
            ChatMessage(
                session_id=session_id,
                role=ChatRole.TOOL,
                content=json.dumps(output),
                tool_name=tool_name,
                tool_output=output,
            )
        )

        if output.get("interaction"):
            interaction_payload = output["interaction"]

    final_ai = ai_messages[-1] if ai_messages else None
    reply = str(final_ai.content).strip() if final_ai and final_ai.content else "Done."

    db.add(ChatMessage(session_id=session_id, role=ChatRole.ASSISTANT, content=reply))
    await db.commit()

    return ChatResponse(reply=reply, tool_calls=tool_calls, interaction=interaction_payload)
