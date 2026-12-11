from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SupplyChain Intelligence"
    app_env: str = "development"
    debug: bool = True

    database_url: str = (
        "postgresql+psycopg://postgres:password@localhost:5432/supplychain_db"
    )

    secret_key: str = "development-only-change-this-secret"

    local_llm_enabled: bool = False
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
