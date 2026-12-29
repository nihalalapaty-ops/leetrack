from fastapi import APIRouter
from app.routers import health,preferences

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health.router)
api_router.include_router(preferences.router)
