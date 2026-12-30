from enum import Enum
from pydantic import BaseModel, Field, HttpUrl

from app.schemas.preferences import Difficulty

class SortBy(str,Enum):
    ID="id"
    TITLE="title"
    DIFFICULTY="difficulty"

class SortOrder(str,Enum):
    ASC="asc"
    DESC="desc"

class ProblemResponse(BaseModel):
    id: int
    title: str
    slug: str
    difficulty: Difficulty
    topics: list[str]
    url: HttpUrl


class ProblemListResponse(BaseModel):
    total: int = Field(ge=0)
    page:int =Field(ge=1)
    limit:int =Field(ge=1)
    total_pages:int =Field(ge=0)
    problems: list[ProblemResponse]
