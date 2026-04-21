from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="CAREPING_", extra="ignore")

    env: str = "development"
    database_url: str = "sqlite:///./careping.db"
    api_base_url: str = "http://localhost:8081"
    webhook_verify_token: str = "replace-with-token"
    whatsapp_phone_number_id: str = ""
    whatsapp_access_token: str = ""
    whatsapp_api_version: str = "v20.0"
    default_timezone: str = "Asia/Kolkata"


settings = Settings()
