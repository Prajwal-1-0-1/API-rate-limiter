import time
import uuid
from app.core.redis_client import redis_client


class SlidingWindowLimiter:
    def __init__(self, limit: int, window: int):
        self.limit = limit
        self.window = window

        self._script = redis_client.register_script("""
            local key = KEYS[1]
            local limit = tonumber(ARGV[1])
            local window = tonumber(ARGV[2])
            local now = tonumber(ARGV[3])
            local member = ARGV[4]

            local window_start = now - window

            redis.call('ZREMRANGEBYSCORE', key, 0, window_start)

            local current = redis.call('ZCARD', key)

            if current >= limit then
                local ttl = redis.call('TTL', key)
                local reset_time = now + ttl
                return {0, current, reset_time, limit}
            end

            redis.call('ZADD', key, now, member)
            redis.call('EXPIRE', key, window)

            local ttl = redis.call('TTL', key)
            local reset_time = now + ttl

            return {1, current + 1, reset_time, limit}
        """)

    async def allow_request(self, key: str) -> tuple[bool, int, int, int]:
        now = time.time()
        redis_key = f"sliding:{key}"
        member = f"{now}:{uuid.uuid4()}"

        result = await self._script(
            keys=[redis_key],
            args=[self.limit, self.window, now, member]
        )

        allowed = bool(result[0])
        current = int(result[1])
        reset_time = int(result[2])
        limit = int(result[3])
        remaining = max(0, limit - current)

        return allowed, remaining, reset_time, limit