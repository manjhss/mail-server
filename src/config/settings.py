from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    host: str = Field(default="127.0.0.1", alias="SMTP_HOST")
    port: int = Field(default=1025, alias="SMTP_PORT")

    database_url: SecretStr = Field(alias="DATABASE_URL")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )


settings = Settings()
