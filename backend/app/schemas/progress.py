
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ProblemStatus(str, Enum):
    PENDING = "pending"
    ATTEMPTED = "attempted"
    SOLVED = "solved"


class ProgressUpdate(BaseModel):
    status: ProblemStatus
    notes: str = Field(default="", max_length=1000)


class ProgressResponse(BaseModel):
    problem_id: int
    status: ProblemStatus
    notes: str = ""
    updated_at: datetime | None = None


class ProgressSummary(BaseModel):
    total_problems: int
    solved: int
    attempted: int
    pending: int
    completion_percentage: float
