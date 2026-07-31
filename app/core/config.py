import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import Field

from pydantic import ConfigDict


load_dotenv()


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    redis_host: str = Field(default="redis", validation_alias="REDIS_HOST")
    redis_port: int = Field(default=6379, validation_alias="REDIS_PORT")
    redis_db: int = Field(default=0, validation_alias="REDIS_DB")
    redis_password: str | None = Field(default=None, validation_alias="REDIS_PASSWORD")

    rate_limit_default_limit: int = Field(default=5, validation_alias="RATE_LIMIT_DEFAULT_LIMIT")
    rate_limit_default_window: int = Field(default=5, validation_alias="RATE_LIMIT_DEFAULT_WINDOW")

    api_host: str = Field(default="0.0.0.0", validation_alias="API_HOST")
    api_port: int = Field(default=8000, validation_alias="API_PORT")
    api_reload: bool = Field(default=False, validation_alias="API_RELOAD")

    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")

settings = Settings()


REDIS_HOST = settings.redis_host
REDIS_PORT = settings.redis_port
REDIS_DB = settings.redis_db
REDIS_PASSWORD = settings.redis_password

RATE_LIMIT_DEFAULT_LIMIT = settings.rate_limit_default_limit
RATE_LIMIT_DEFAULT_WINDOW = settings.rate_limit_default_window

API_HOST = settings.api_host
API_PORT = settings.api_port
API_RELOAD = settings.api_reload

LOG_LEVEL = settings.log_level