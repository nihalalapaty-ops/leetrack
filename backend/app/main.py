
import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

from app.exceptions import (
    register_exception_handlers,
)

from app.routers.api import api_router

from app.core.security_headers import (
    SecurityHeadersMiddleware,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(name)s - "
        "%(levelname)s - %(message)s"
    ),
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("LeeTrack API starting")

    yield

    logger.info("LeeTrack API shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.add_middleware(
    SecurityHeadersMiddleware,
)


register_exception_handlers(app)


@app.get("/")
def root():

    return {
        "project": "LeeTrack",
        "tagline": "Solve. Track. Improve. Repeat.",
        "message": "Welcome to LeeTrack API",
        "version": settings.APP_VERSION,
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "leetrack-backend",
    }


app.include_router(api_router)
