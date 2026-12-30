
from datetime import date

from pydantic import BaseModel, Field


class SessionCreate(BaseModel):
    problem_id: int
    duration_minutes: int = Field(ge=1, le=1440)
    solved: bool = False
    practice_date: date = Field(
        default_factory=date.today
    )


class SessionResponse(SessionCreate):
    id: int


class SessionSummary(BaseModel):
    total_sessions: int
    total_minutes: int
    solved_sessions: int
    current_streak: int
    longest_streak: int
