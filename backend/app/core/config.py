from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    # Set these values in the local .env file. No reusable secrets are shipped
    # with the repository.
    DATABASE_URL: str
    SECRET_KEY: str
    ENCRYPTION_KEY: str

    DEMO_MODE: bool = False
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    REDIS_HOST: str = "redis"
    RABBITMQ_HOST: str = "rabbitmq"
    RABBITMQ_USER: str
    RABBITMQ_PASSWORD: str
    LLM_PROVIDER: str = "openai"  # "openai" | "gemini"
    LLM_API_KEY: str = ""
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASS: str = ""
    SMTP_FROM: str = "noreply@example.invalid"

    # Admin bootstrap is optional. When both are configured, main.py creates
    # the first admin user at startup using these values.
    ADMIN_EMAIL: str = ""
    ADMIN_PASSWORD: str = ""

    # S3 Configuration (optional - for cloud storage)
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = ""
    AWS_REGION: str = "us-east-1"
    S3_ENDPOINT_URL: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
