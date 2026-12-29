from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings,SettingsConfigDict

BASE_DIR=Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    APP_NAME:str="LeeTrack API"
    APP_VERSION:str="0.1.0"
    APP_DESCRIPTION:str="AI-powered daily LeetCode companion"
    APP_ENV:str="development"
    DEBUG:bool=False
    TIMEZONE:str="Asia/Kolkata"
    CORS_ORIGINS:list[str]=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    model_config=SettingsConfigDict(
        env_file=BASE_DIR/".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()