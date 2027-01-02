
from collections import deque
from math import ceil
from threading import Lock
from time import monotonic
from typing import Callable

from fastapi import HTTPException, Request

from app.config import settings


class RateLimiter:

    def __init__(
        self,
        limit: int,
        window_seconds: int,
        clock: Callable[[], float] = monotonic,
        max_keys: int = 10000,
    ):

        if limit < 1 or window_seconds < 1:
            raise ValueError(
                "Rate limit and window must be positive"
            )

        if max_keys < 1:
            raise ValueError(
                "Maximum keys must be positive"
            )

        self.limit = limit

        self.window_seconds = window_seconds

        self.clock = clock

        self.max_keys = max_keys

        self.requests: dict[
            str, deque[float]
        ] = {}

        self.lock = Lock()

    def _cleanup(self, now: float):

        expired_keys = []

        for key, timestamps in self.requests.items():

            while (
                timestamps
                and now - timestamps[0]
                >= self.window_seconds
            ):

                timestamps.popleft()

            if not timestamps:
                expired_keys.append(key)

        for key in expired_keys:

            del self.requests[key]

    def check(self, key: str) -> tuple[bool, int]:

        with self.lock:

            now = self.clock()

            self._cleanup(now)

            if key not in self.requests:

                if len(self.requests) >= self.max_keys:

                    return False, self.window_seconds

                self.requests[key] = deque()

            timestamps = self.requests[key]

            if len(timestamps) >= self.limit:

                retry_after = ceil(
                    self.window_seconds
                    - (now - timestamps[0])
                )

                return False, max(1, retry_after)

            timestamps.append(now)

            return True, 0

    def reset(self):

        with self.lock:

            self.requests.clear()


login_rate_limiter = RateLimiter(
    limit=settings.LOGIN_RATE_LIMIT,
    window_seconds=settings.LOGIN_RATE_WINDOW_SECONDS,
)

register_rate_limiter = RateLimiter(
    limit=settings.REGISTER_RATE_LIMIT,
    window_seconds=settings.REGISTER_RATE_WINDOW_SECONDS,
)


def get_client_key(request: Request) -> str:

    if request.client is None:

        return "unknown-client"

    return request.client.host


def enforce_rate_limit(
    request: Request,
    limiter: RateLimiter,
):

    allowed, retry_after = limiter.check(
        get_client_key(request)
    )

    if not allowed:

        raise HTTPException(
            status_code=429,
            detail="Too many requests. Try again later.",
            headers={
                "Retry-After": str(retry_after),
            },
        )


def limit_login(request: Request):

    enforce_rate_limit(
        request,
        login_rate_limiter,
    )


def limit_registration(request: Request):

    enforce_rate_limit(
        request,
        register_rate_limiter,
    )
