"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the Oncology Data Curation Copilot."""

    app_name: str = "Oncology Data Curation Copilot API"
    database_url: str = "postgresql+psycopg://oncology_user:change_me_local_demo_only@localhost:5432/oncology_curation"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    auto_seed_demo: bool = True
    dataset_version: str = "v1.0"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def has_valid_gemini_key(self) -> bool:
        key = (self.gemini_api_key or "").strip()
        if not key:
            return False
        lower = key.lower()
        return "your_" not in lower and "placeholder" not in lower and "example" not in lower


@lru_cache
def get_settings() -> Settings:
    return Settings()
