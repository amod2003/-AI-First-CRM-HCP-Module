from functools import lru_cache

from langchain_groq import ChatGroq

from app.config import get_settings


@lru_cache
def get_primary_llm() -> ChatGroq:
    """Fast tool-calling / entity-extraction model used by the agent's reasoning loop."""
    settings = get_settings()
    return ChatGroq(model=settings.groq_primary_model, api_key=settings.groq_api_key, temperature=0)


@lru_cache
def get_summary_llm() -> ChatGroq:
    """Larger model used for longer, narrative synthesis (e.g. QBR-style history summaries)."""
    settings = get_settings()
    return ChatGroq(model=settings.groq_summary_model, api_key=settings.groq_api_key, temperature=0.3)
