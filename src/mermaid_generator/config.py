from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr
    openai_base_url: str
    openai_model: str

    mermaid_theme: Literal["default", "forest", "dark", "neutral", "base"] = "default"
    mermaid_background: str = "white"
    mermaid_timeout: int = Field(default=60, gt=0, le=300)
    puppeteer_config_path: Path | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()


def clear_settings_cache() -> None:
    get_settings.cache_clear()

