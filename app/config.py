"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Database
    database_url: str
    turso_token: str

    # APIs
    mistral_api_key: str | None = None
    hf_token: str | None = None

    # Application
    environment: Literal["development", "production"] = "development"
    log_level: str = "INFO"

    # Model Configuration
    device: Literal["auto", "mps", "cuda", "cpu"] = "auto"
    max_loaded_models: int = 6
    confidence_threshold: float = 0.65

    # CORS
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"


# Global settings instance
settings = Settings()
