import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "PanPos Product Hunter & Laos Ads Intelligence"
    APP_ENV: str = "production"
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    CORS_ORIGINS: List[str] = ["*"]

    # Gemini Vision AI Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash-lite"

    # Optional Pancake POS Settings (for DNA reconciliation if available)
    PANPOS_SHOP_ID: str = ""
    PANPOS_API_KEY: str = ""
    PANPOS_BASE_URL: str = "https://pos.pancake.vn"
    PANPOS_DB_PATH: str = ""

    # Storage Paths
    DATA_DIR: str = str(BASE_DIR / "data")

    class Config:
        env_file = str(BASE_DIR / ".env")
        extra = "allow"


settings = Settings()
os.makedirs(settings.DATA_DIR, exist_ok=True)
