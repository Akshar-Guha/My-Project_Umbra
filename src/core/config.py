import logging
import os
from typing import List, Optional, Union

from pydantic import AnyHttpUrl, validator, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Unified configuration settings for the Umbra Educational Data Platform.
    All settings are loaded from environment variables with sensible defaults.
    """

    # API and Project Configuration
    API_VERSION: str = "v1"
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Umbra Educational Data Platform"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # Security and JWT Settings
    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY", "default_super_secret_key_for_dev_only"
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    SECRET_KEY: str = os.getenv("SECRET_KEY", "default-secret-key-change-in-production")

    # Database Configuration - Individual service databases
    USER_SERVICE_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/user_service"
    )
    COURSE_SERVICE_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/course_service"
    )
    RECOMMENDATION_SERVICE_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/recommendation_service"
    )
    BUSINESS_SERVICE_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/business_service"
    )
    NOTIFICATION_SERVICE_DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/notification_service"
    )

    # Legacy database settings for backward compatibility
    DATABASE_URL: Optional[str] = None
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
    DB_USER: str = os.getenv("DB_USER", "umbra_user")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "umbra_password")
    DB_NAME: str = os.getenv("DB_NAME", "umbra_db")

    # RabbitMQ Configuration
    RABBITMQ_URL: str = Field(default="amqp://guest:guest@localhost:5672/")

    # Redis Configuration
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # MLflow Configuration
    MLFLOW_TRACKING_URI: str = Field(default="http://localhost:5000")

    # SSL Configuration
    USE_SSL: bool = os.getenv("USE_SSL", "false").lower() == "true"
    SSL_CERT_FILE: str = os.getenv("SSL_CERT_FILE", "cert.pem")
    SSL_KEY_FILE: str = os.getenv("SSL_KEY_FILE", "key.pem")

    # CORS Configuration
    # Comma-separated list for dev CORS; include 3001 for Vite alt port
    CORS_ORIGINS: str = Field(default="http://localhost:3000,http://localhost:3001,http://localhost:8080")

    # Webhook Configuration
    WEBHOOK_SECRET_KEY: str = os.getenv(
        "WEBHOOK_SECRET_KEY", "webhook-secret-key-change-in-production"
    )

    # Admin Credentials
    INITIAL_ADMIN_USERNAME: str = os.getenv("INITIAL_ADMIN_USERNAME", "admin")
    INITIAL_ADMIN_PASSWORD: str = os.getenv("INITIAL_ADMIN_PASSWORD", "admin")

    # FastAPI Settings
    FASTAPI_BASE_URL: str = os.getenv(
        "FASTAPI_BASE_URL", "http://localhost:8000/api/v1"
    )

    # Logging Settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "logs")

    # CORS Settings
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    def __post_init__(self):
        """Build DATABASE_URL if not explicitly provided"""
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@"
                f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


# Create the global settings instance
settings = Settings()

# Initialize logging for this module
logger = logging.getLogger(__name__)

# Log configuration on import (only in development)
if settings.ENVIRONMENT == "development":
    logger.info(f"Loaded settings for environment: {settings.ENVIRONMENT}")
    logger.info(
        "Configuration loaded for development environment",
        extra={
            "environment": settings.ENVIRONMENT,
            "database_host": settings.DB_HOST,
            "log_level": settings.LOG_LEVEL,
        },
    )
