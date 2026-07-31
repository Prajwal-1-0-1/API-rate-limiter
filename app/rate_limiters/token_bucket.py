import time
import math
from app.core.redis_client import redis_client


class TokenBucketLimiter:
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate

        self._script = redis_client.register_script("""
            local key = KEYS[1]
            local capacity = tonumber(ARGV[1])
            local refill_rate = tonumber(ARGV[2])
            local now = tonumber(ARGV[3])

            local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
            local tokens = tonumber(bucket[1])
            local last_refill = tonumber(bucket[2])

            if tokens == nil then
                tokens = capacity
                last_refill = now
            else
                local elapsed = now - last_refill
                local new_tokens = math.min(capacity, tokens + elapsed * refill_rate)
                tokens = new_tokens
                last_refill = now
            end

            local allowed = false
            if tokens >= 1 then
                tokens = tokens - 1
                allowed = true
            end

            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', last_refill)
            redis.call('EXPIRE', key, math.ceil(capacity / refill_rate) + 1)

            local ttl = redis.call('TTL', key)
            local reset_time = now + ttl

            return {allowed, tokens, reset_time, capacity}
        """)

    async def allow_request(self, key: str) -> tuple[bool, float, int, int]:
        now = time.time()
        redis_key = f"token_bucket:{key}"
        result = await self._script(
            keys=[redis_key],
            args=[self.capacity, self.refill_rate, now]
        )

        allowed = bool(result[0])
        tokens = float(result[1])
        reset_time = int(result[2])
        capacity = int(result[3])
        remaining = max(0, math.floor(tokens))

        return allowed, remaining, reset_time, capacity