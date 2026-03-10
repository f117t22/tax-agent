"""Application configuration with secure defaults."""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "CPA Bookkeeping Tool"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./bookkeeping.db"

    # Security
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "change-me-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # File upload
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 50
    ALLOWED_EXTENSIONS: set = {".pdf", ".csv", ".xlsx", ".xls"}

    # Encryption key for uploaded documents (Fernet-compatible, base64-encoded 32 bytes)
    FILE_ENCRYPTION_KEY: str = os.environ.get("FILE_ENCRYPTION_KEY", "")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
