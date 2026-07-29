from app.core.redis_client import redis_client as r

class RateLimiter:
    def __init__(self,limit: int = 5,window: int = 60):
        self.limit = limit
        self.window = window

    def is_allowed(self,client_id: str) -> bool:
        key = f"rate_limit:{client_id}"

        count = r.incr(key)

        if count == 1:
            r.expire(key,self.window)

        return count <= self.limit


        
    
        