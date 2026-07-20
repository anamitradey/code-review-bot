# app/config.py
"""Centralized application configuration.

All secrets are optional so the app (and the dashboard CRUD API) can boot
without GitHub / LLM credentials configured. Features that need a given
secret validate its presence lazily, at call time.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Database ---
    DATABASE_URL: str = "sqlite:///./dev.db"

    # --- GitHub App ---
    APP_ID: str | None = None
    PRIVATE_KEY_PATH: str | None = None
    WEBHOOK_SECRET: str | None = None

    # --- LLM providers ---
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None

    # --- CORS (comma-separated origins) ---
    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (reads .env / environment once)."""
    return Settings()
