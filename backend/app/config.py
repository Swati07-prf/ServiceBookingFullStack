from pathlib import Path
from typing import Annotated
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[2] / ".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg://slotwise:slotwise@localhost:5432/slotwise"
    test_database_url: str = "postgresql+psycopg://slotwise:slotwise@localhost:5432/slotwise_test"
    jwt_secret: str = Field(min_length=32)
    jwt_minutes: int = Field(default=60, gt=0)
    admin_email: str = "admin@example.com"
    admin_password: str | None = None
    cancel_cutoff_hours: int = Field(default=2, ge=0)
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5173", "http://localhost:8080"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("database_url", mode="before")
    @classmethod
    def use_psycopg_driver(cls, value):
        if isinstance(value, str):
            for scheme in ("postgres://", "postgresql://"):
                if value.startswith(scheme):
                    return "postgresql+psycopg://" + value[len(scheme):]
        return value


settings = Settings()
