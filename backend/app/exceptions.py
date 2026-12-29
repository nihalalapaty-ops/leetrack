import logging
from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse

from app.schemas.common import ErrorResponse

logger = logging.getLogger(__name__)

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(Exception)
    async def internal_server_error(
        request: Request,
        exc: Exception,
    ):
        logger.error(
            "Unhandled error",
            exc_info =(type(exc),exc,exc.__traceback__),
        )

        response = ErrorResponse(
            error="Internal server error",
        )
        return JSONResponse(
            status_code=500,
            content=response.model_dump(),
        )