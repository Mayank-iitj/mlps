from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "MPLS Guardian AI"
    app_version: str = "1.0.0"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./mpls_guardian.db"

    # JWT
    secret_key: str = "mpls-guardian-ai-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    # AI
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

    # CORS
    cors_origins: list = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()