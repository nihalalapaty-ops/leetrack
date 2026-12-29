from fastapi import APIRouter
from app.config import settings
from app.schemas.common import RootResponse

router = APIRouter(tags=["General"])

@router.get("/",response_model=RootResponse)
def root() -> RootResponse:
    return RootResponse(
        project="LeeTrack",
        tagline="Solve. Track. Improve. Repeat",
        message="Welcome to LeeTrack API",
        version=settings.APP_VERSION,
    )