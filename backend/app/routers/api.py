from fastapi import APIRouter
from app.routers import health,preferences,problems

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health.router)
api_router.include_router(preferences.router)
api_router.include_router(problems.router)