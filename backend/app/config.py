
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    APP_NAME: str = "LeeTrack API"

    APP_VERSION: str = "0.1.0"

    APP_DESCRIPTION: str = (
        "AI-powered daily LeetCode companion"
    )

    APP_ENV: str = "development"

    DEBUG: bool = False

    TIMEZONE: str = "Asia/Kolkata"

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    JWT_SECRET_KEY: SecretStr = Field(
        min_length=32
    )

    JWT_ALGORITHM: Literal["HS256"] = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        ge=1,
        le=1440,
    )

    LOGIN_RATE_LIMIT: int = Field(
        default=5,
        ge=1,
        le=100,
    )

    LOGIN_RATE_WINDOW_SECONDS: int = Field(
        default=60,
        ge=1,
        le=3600,
    )

    REGISTER_RATE_LIMIT: int = Field(
        default=5,
        ge=1,
        le=100,
    )

    REGISTER_RATE_WINDOW_SECONDS: int = Field(
        default=300,
        ge=1,
        le=86400,
    )

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, value: SecretStr):

        secret = value.get_secret_value()

        normalized = secret.strip().lower()

        placeholders = {
            "replace-with-your-generated-secret",
            "change-me",
            "your-secret-key",
        }

        if normalized in placeholders:
            raise ValueError(
                "JWT secret must not be a placeholder"
            )

        if len(secret.strip()) < 32:
            raise ValueError(
                "JWT secret must contain at least 32 characters"
            )

        if len(set(secret)) < 8:
            raise ValueError(
                "JWT secret has insufficient character diversity"
            )

        return value

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )


@lru_cache
def get_settings() -> Settings:

    return Settings()


settings = get_settings()
