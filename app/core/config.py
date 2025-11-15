from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Finance Tracker API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = "postgresql://user:password@localhost/finance_tracker"
    DATABASE_SCHEMA: str = "dev"

    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    DISABLE_RATE_LIMITING: bool = False

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = "1234"
    REDIS_DB: int = 0
    CACHE_TTL_INSIGHTS: int = 300
    CACHE_TTL_REPORTS: int = 1800
    CACHE_TTL_CATEGORIES: int = 3600

    ALLOWED_HOSTS: List[str] = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()
