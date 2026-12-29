from fastapi import APIRouter
from app.config import settings
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])

@router.get("/health",response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service="leetrack-backend",
        environment=settings.APP_ENV,
    )

