
from fastapi import APIRouter

from app.routers import (
    health,
    preferences,
    problems,
    analytics,
    recommendations,
    progress,
    sessions,
    auth,
)


api_router = APIRouter(
    prefix="/api/v1"
)

api_router.include_router(health.router)
api_router.include_router(preferences.router)
api_router.include_router(problems.router)
api_router.include_router(analytics.router)
api_router.include_router(recommendations.router)
api_router.include_router(progress.router)
api_router.include_router(sessions.router)
api_router.include_router(auth.router)
