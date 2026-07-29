from fastapi import FastAPI
from app.limiter import RateLimiter

app = FastAPI()

limiter = RateLimiter(limit=5, window=60)


@app.get("/")
def home():
    allowed = limiter.is_allowed("test_user")

    if allowed:
        return {"message": "Request Allowed"}

    return {"message": "Rate Limit Exceeded"}