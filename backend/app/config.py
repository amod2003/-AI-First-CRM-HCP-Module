from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://crm_user:crm_password@localhost:5432/hcp_crm"

    # The assignment spec calls for gemma2-9b-it, but Groq has since decommissioned it
    # (confirmed live: "model_decommissioned" from the chat completions API). Defaulting to
    # llama-3.1-8b-instant as the closest currently-supported equivalent (small/fast,
    # tool-calling capable) — see README for details. Override via GROQ_PRIMARY_MODEL if
    # Groq reinstates gemma2-9b-it or you prefer a different model.
    groq_api_key: str = ""
    groq_primary_model: str = "llama-3.1-8b-instant"
    groq_summary_model: str = "llama-3.3-70b-versatile"

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
