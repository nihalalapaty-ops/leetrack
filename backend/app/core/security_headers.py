
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


SENSITIVE_PREFIXES = (
    "/api/v1/auth",
    "/api/v1/progress",
    "/api/v1/sessions",
    "/api/v1/recommendations",
)


def apply_security_headers(
    response,
    path: str,
):

    response.headers[
        "X-Content-Type-Options"
    ] = "nosniff"

    response.headers[
        "X-Frame-Options"
    ] = "DENY"

    response.headers[
        "Referrer-Policy"
    ] = "no-referrer"

    if any(
        path == prefix
        or path.startswith(prefix + "/")
        for prefix in SENSITIVE_PREFIXES
    ):

        response.headers[
            "Cache-Control"
        ] = "no-store"

    return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):

    async def dispatch(
        self,
        request: Request,
        call_next,
    ):

        response = await call_next(request)

        return apply_security_headers(
            response,
            request.url.path,
        )
