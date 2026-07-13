from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://crm_user:crm_password@localhost:5432/hcp_crm"

    groq_api_key: str = ""
    groq_primary_model: str = "gemma2-9b-it"
    groq_summary_model: str = "llama-3.3-70b-versatile"

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
