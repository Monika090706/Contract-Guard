"""Application settings loaded from environment variables using Pydantic Settings."""
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Central configuration for ContractGuard AI."""

    app_name: str = "ContractGuard AI"
    app_version: str = "1.0.0"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///contractguard.db"

    # Security & JWT
    secret_key: str = "contractguard-super-secret-key-change-in-production-2026-xyz"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # Document Encryption at Rest (Fernet key)
    # Generate default if not provided
    fernet_key: str = Fernet.generate_key().decode()

    # Vector Database Storage
    chroma_persist_dir: str = str(BASE_DIR / "chroma_data")

    # Storage paths
    upload_dir: str = str(BASE_DIR / "storage" / "uploads")
    reports_dir: str = str(BASE_DIR / "storage" / "reports")

    # Multi-Agent / AI Providers
    google_api_key: Optional[str] = None
    offline_heuristic_fallback: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

# Ensure directories exist
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.reports_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
