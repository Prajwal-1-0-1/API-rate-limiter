import time
from app.core.redis_client import redis_client


class RateLimiter:
    def __init__(self, limit: int = 5, window: int = 60):
        self.limit = limit
        self.window = window

        self._script = redis_client.register_script("""
            local key = KEYS[1]
            local limit = tonumber(ARGV[1])
            local window = tonumber(ARGV[2])
            local now = tonumber(ARGV[3])

            local count = redis.call('INCR', key)

            if count == 1 then
                redis.call('EXPIRE', key, window)
            end

            local ttl = redis.call('TTL', key)
            local reset_time = now + ttl

            return {count, reset_time, limit}
        """)

    async def is_allowed(self, client_id: str) -> tuple[bool, int, int, int]:
        key = f"rate_limit:{client_id}"
        now = time.time()
        result = await self._script(keys=[key], args=[self.limit, self.window, now])

        count = int(result[0])
        reset_time = int(result[1])
        limit = int(result[2])
        remaining = max(0, limit - count)

        return count <= limit, remaining, reset_time, limit