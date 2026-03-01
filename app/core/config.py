from functools import lru_cache
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NAWIA v0.1"
    environment: str = "local"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg2://nawia:nawia@localhost:5432/nawia"
    admin_token: str = "change-me"
    api_key_pepper: str = "change-me"

    cors_origins: list[str] = Field(default_factory=lambda: ["*"])
    metrics_auth_token: str | None = None
    public_cache_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return []
            if value.startswith("["):
                import json

                loaded = json.loads(value)
                if isinstance(loaded, list):
                    return [str(item).strip() for item in loaded if str(item).strip()]
            return [item.strip() for item in value.split(",") if item.strip()]
        return []

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"prod", "production"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
