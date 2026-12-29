import logging
from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse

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

        return JSONResponse(
            status_code=500,
            content={
                "success":False,
                "error":"Internal server error",
            },
        )