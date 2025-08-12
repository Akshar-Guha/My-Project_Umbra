"""
Centralized settings management for Umbra Educational Data Platform.
"""

from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    app_name: str = Field(default="Umbra Educational Data Platform", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")

    # Environment
    environment: str = Field(default="development", env="ENVIRONMENT")

    # API Configuration
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")

    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    database_echo: bool = Field(default=False, env="DATABASE_ECHO")

    # Security
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    # External Services
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")
    rabbitmq_url: Optional[str] = Field(default=None, env="RABBITMQ_URL")

    # MLflow
    mlflow_tracking_uri: str = Field(..., env="MLFLOW_TRACKING_URI")
    mlflow_model_registry_uri: Optional[str] = Field(
        default=None, env="MLFLOW_MODEL_REGISTRY_URI"
    )

    # MCP Servers
    mcp_server_port: int = Field(default=8001, env="MCP_SERVER_PORT")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
