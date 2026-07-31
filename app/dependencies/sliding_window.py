import time
from fastapi import HTTPException, Request
from app.rate_limiters.sliding_window import SlidingWindowLimiter
from app.core.config import settings


sliding_limiter = SlidingWindowLimiter(
    limit=settings.rate_limit_default_limit,
    window=settings.rate_limit_default_window,
)


async def sliding_window_dependency(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    key = f"sliding:{client_ip}"

    allowed, remaining, reset_time, limit = await sliding_limiter.allow_request(key)

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={
                "Retry-After": str(max(1, reset_time - int(time.time())))
            },
        )

    return allowed, remaining, reset_time, limit