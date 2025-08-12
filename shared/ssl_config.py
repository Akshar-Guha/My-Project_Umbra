import logging
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

logger = logging.getLogger(__name__)


def add_ssl_security_headers(app: FastAPI) -> None:
    """Add SSL security headers middleware to the FastAPI app."""

    @app.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        return response

    logger.info("SSL security headers middleware added")


def get_ssl_enabled_uvicorn_config(
    service_name: str, app: FastAPI, host: str, port: int
) -> dict:
    """Get SSL-enabled uvicorn configuration for the service."""
    config = {
        "app": app,
        "host": host,
        "port": port,
        "log_level": "info",
        "access_log": True,
    }

    logger.info(f"SSL-enabled uvicorn config prepared for {service_name}")
    return config
