from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "MechSense-AI"
    app_env: str = "development"
    debug: bool = True
    database_url: str
    api_v1_prefix: str = "/api/v1"
    frontend_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"
    knowledge_similarity_threshold: float | None = Field(default=None, ge=0.0, le=1.0)

    # Authentication
    jwt_secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)

    # Google OAuth
    google_client_id: str | None = None
    google_client_secret: str | None = None

    # Email OTP
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    otp_expire_minutes: int = Field(default=5, gt=0)
    otp_resend_cooldown_seconds: int = Field(default=60, gt=0)


settings = Settings()
