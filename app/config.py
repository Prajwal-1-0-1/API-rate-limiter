import os
from dotenv import load_dotenv

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

print(f"[config] REDIS_HOST={REDIS_HOST!r}, REDIS_PORT={REDIS_PORT!r}")