from functools import lru_cache
from urllib.parse import urlparse

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    cors_origins: list[str] = Field(default_factory=list)

    app_name: str = "SupplyChain Intelligence"
    app_env: str = "development"
    debug: bool = False

    database_url: str
    secret_key: str
    access_token_expire_minutes: int = Field(default=30, gt=0)

    local_llm_enabled: bool = False
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_security_settings(self):
        if not self.secret_key.strip():
            raise ValueError("SECRET_KEY must not be empty.")

        is_production = self.app_env.strip().lower() == "production"

        if is_production:
            if self.debug:
                raise ValueError("DEBUG must be false in production.")

            if len(self.secret_key) < 32:
                raise ValueError(
                    "Production SECRET_KEY must contain at least 32 characters."
                )

            placeholders = (
                "development-only-change-this-secret",
                "replace-this",
                "ci-test-secret",
            )

            if any(value in self.secret_key.lower() for value in placeholders):
                raise ValueError(
                    "Production SECRET_KEY cannot use a placeholder value."
                )

        for origin in self.cors_origins:
            if "*" in origin:
                raise ValueError("Wildcard CORS origins are not allowed.")

            parsed = urlparse(origin)

            if (
                not origin.strip()
                or parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.path != ""
                or parsed.query
                or parsed.fragment
            ):
                raise ValueError(f"Invalid CORS origin: {origin}")

            try:
                _ = parsed.port
            except ValueError as exc:
                raise ValueError(
                    f"Invalid port in CORS origin: {origin}"
                ) from exc

            if is_production and parsed.scheme != "https":
                raise ValueError(
                    "Production CORS origins must use HTTPS."
                )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
