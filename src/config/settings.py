from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """App settings loaded from environment variables and .env."""

    host: str = Field(default="127.0.0.1", alias="SMTP_HOST")
    port: int = Field(default=1025, alias="SMTP_PORT")

    database_url: SecretStr = Field(alias="DATABASE_URL")

    # Comma-separated list of hosted domains, e.g. "a.com,b.com".
    smtp_domains: str = Field(default="", alias="SMTP_DOMAINS")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def hosted_domains(self) -> set[str]:
        """The hosted domains as a clean set."""
        return {
            domain.strip().lower()
            for domain in self.smtp_domains.split(",")
            if domain.strip()
        }


settings = Settings()
