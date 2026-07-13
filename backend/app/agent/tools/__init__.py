from uuid import UUID

from langchain_core.tools import StructuredTool
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.tools.edit_interaction import make_edit_interaction_tool
from app.agent.tools.log_interaction import make_log_interaction_tool
from app.agent.tools.search_hcp_profile import make_search_hcp_profile_tool
from app.agent.tools.search_materials import make_search_materials_tool
from app.agent.tools.suggest_next_best_action import make_suggest_next_best_action_tool
from app.agent.tools.summarize_hcp_history import make_summarize_hcp_history_tool


def build_tools(db: AsyncSession, rep_id: UUID) -> list[StructuredTool]:
    """Build all agent tools bound to this request's db session and rep."""
    return [
        make_log_interaction_tool(db, rep_id),
        make_edit_interaction_tool(db, rep_id),
        make_search_hcp_profile_tool(db, rep_id),
        make_search_materials_tool(db, rep_id),
        make_suggest_next_best_action_tool(db, rep_id),
        make_summarize_hcp_history_tool(db, rep_id),
    ]
