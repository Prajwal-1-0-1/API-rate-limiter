from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import RequestLoggingMiddleware
from app.core.exceptions import register_exception_handlers
from app.core.redis_client import redis_client
from app.rate_limiters.fixed_Window import RateLimiter
from app.rate_limiters.token_bucket import TokenBucketLimiter
from app.dependencies.sliding_window import sliding_window_dependency, sliding_limiter


setup_logging()

import logging

logger = logging.getLogger(__name__)


limiter = RateLimiter(limit=settings.rate_limit_default_limit, window=settings.rate_limit_default_window)
token_bucket = TokenBucketLimiter(capacity=settings.rate_limit_default_limit, refill_rate=1.0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up")
    try:
        await redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        raise

    yield

    logger.info("Application shutting down")
    await redis_client.aclose()
    logger.info("Redis connection closed")


app = FastAPI(
    title="API Rate Limiter",
    description="A production-ready rate limiting service with multiple algorithms",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestLoggingMiddleware)

register_exception_handlers(app)


@app.get("/health")
async def health_check():
    try:
        await redis_client.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception:
        return {"status": "unhealthy", "redis": "disconnected"}


@app.get("/")
async def fixed_window_endpoint():
    allowed, remaining, reset_time, limit = await limiter.is_allowed("test_user")

    if allowed:
        return {
            "message": "Request Allowed",
            "algorithm": "fixed_window",
            "limit": limit,
            "remaining": remaining,
            "reset": reset_time,
        }

    return {
        "message": "Rate Limit Exceeded",
        "algorithm": "fixed_window",
        "limit": limit,
        "remaining": remaining,
        "reset": reset_time,
    }



@app.get("/sliding")
async def sliding_window_endpoint(
    rate_limit=Depends(sliding_window_dependency),
):
    allowed, remaining, reset_time, limit = rate_limit

    return {
        "message": "Request Allowed",
        "algorithm": "sliding_window",
        "limit": limit,
        "remaining": remaining,
        "reset": reset_time,
    }




@app.get("/token-bucket")
async def token_bucket_endpoint():
    allowed, remaining, reset_time, capacity = await token_bucket.allow_request("test_user")

    if allowed:
        return {
            "message": "Allowed",
            "tokens_remaining": remaining,
            "algorithm": "token_bucket",
            "capacity": capacity,
            "reset": reset_time,
        }

    return {
        "message": "Rate Limit Exceeded",
        "tokens_remaining": remaining,
        "algorithm": "token_bucket",
        "capacity": capacity,
        "reset": reset_time,
    }