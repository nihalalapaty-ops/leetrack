from enum import Enum
from pydantic import BaseModel,Field


class SkillLevel(str,Enum):
    BEGINNER="beginner"
    INTERMEDIATE="intermediate"
    ADVANCED="advanced"

class Difficulty(str,Enum):
    EASY="easy"
    MEDIUM="medium"
    HARD="hard"


class PreferencesRequest(BaseModel):
    skill_level:SkillLevel
    preferred_difficulty:Difficulty

    daily_goal:int=Field(
        default=1,
        ge=1,
        le=10,
    )

    practice_minutes:int=Field(
        default=30,
        ge=5,
        le=300,
    )

class PreferencesResponse(BaseModel):
    success:bool
    message:str
    preferences:PreferencesRequest