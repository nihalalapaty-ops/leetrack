
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_recommendation_service
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.recommendation_service import (
    RecommendationService,
)


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


@router.post(
    "/daily",
    response_model=RecommendationResponse,
)
def get_daily_recommendations(
    request: RecommendationRequest,
    service: Annotated[
        RecommendationService,
        Depends(get_recommendation_service),
    ],
) -> RecommendationResponse:

    return service.recommend(request)
