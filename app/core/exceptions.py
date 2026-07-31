from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from app.core.logging import setup_logging

setup_logging()

import logging

logger = logging.getLogger(__name__)


class RateLimitExceeded(Exception):
    def __init__(self, detail: str, retry_after: int | None = None):
        self.detail = detail
        self.retry_after = retry_after
        super().__init__(detail)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
        headers = {}
        if exc.retry_after:
            headers["Retry-After"] = str(exc.retry_after)
        return JSONResponse(
            status_code=429,
            content={"detail": exc.detail},
            headers=headers,
        )

    @app.exception_handler(RedisError)
    async def redis_error_handler(request: Request, exc: RedisError) -> JSONResponse:
        logger.error(
            "Redis connection error",
            extra={
                "path": request.url.path,
                "error": str(exc),
            },
        )
        return JSONResponse(
            status_code=503,
            content={"detail": "Rate limiting service temporarily unavailable"},
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled exception",
            extra={
                "path": request.url.path,
                "error": str(exc),
            },
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )