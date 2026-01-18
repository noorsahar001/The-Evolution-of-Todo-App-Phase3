"""Application configuration loaded from environment variables.

Per FR-017: All secrets (database URL, JWT secret) MUST be in environment variables.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str

    # JWT Configuration
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # CORS
    cors_origins: str = "http://localhost:3000,https://the-evolution-of-todo-app-phase2.vercel.app"

    # Environment - set to "production" on Hugging Face
    environment: str = "development"

    # AI Chatbot - Phase 3
    # Note: Default API key is for development only. Set COHERE_API_KEY in production.
    cohere_api_key: str = ""
    # Updated model: command-r-plus deprecated Sept 2025, use command-a-03-2025
    cohere_model: str = "command-a-03-2025"
    max_conversation_history: int = 50

    # Seed user configuration (optional)
    seed_user_email: str = "demo@example.com"
    seed_user_password: str = "Demo@123456"

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment.lower() == "production"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
