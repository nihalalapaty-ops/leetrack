
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.schemas.common import ErrorResponse

from app.core.security_headers import (
    apply_security_headers,
)


logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ):

        logger.error(
            "Unhandled application error: %s",
            type(exc).__name__,
        )

        response = JSONResponse(
            status_code=500,
            content=ErrorResponse(
                error="Internal server error"
            ).model_dump(),
        )

        return apply_security_headers(
            response,
            request.url.path,
        )
