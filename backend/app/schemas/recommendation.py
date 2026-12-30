
from pydantic import BaseModel, Field

from app.schemas.preferences import PreferencesRequest
from app.schemas.problem import ProblemResponse


class RecommendationRequest(PreferencesRequest):
    solved_problem_ids: list[int] = Field(
        default_factory=list
    )

    preferred_topic: str | None = None


class RecommendedProblem(BaseModel):
    problem: ProblemResponse
    reason: str
    estimated_minutes: int


class RecommendationResponse(BaseModel):
    total_recommended: int
    estimated_total_minutes: int
    recommendations: list[RecommendedProblem]
