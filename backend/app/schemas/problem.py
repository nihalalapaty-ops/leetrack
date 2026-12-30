
from pydantic import BaseModel, Field, HttpUrl

from app.schemas.preferences import Difficulty


class ProblemResponse(BaseModel):
    id: int
    title: str
    slug: str
    difficulty: Difficulty
    topics: list[str]
    url: HttpUrl


class ProblemListResponse(BaseModel):
    total: int = Field(ge=0)
    problems: list[ProblemResponse]
