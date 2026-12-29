from fastapi import APIRouter
from app.config import settings

router = APIRouter(tags=["General"])

@router.get("/")
def root():
    return{
        "project":"LeeTrack",
        "tagline":"Solve. Track. Improve. Repeat",
        "message":"Welcome to LeeTrack API",
        "version":settings.APP_VERSION,
    }