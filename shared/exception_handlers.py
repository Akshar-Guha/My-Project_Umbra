import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from .exceptions import ConfigurationException, UmbraException

logger = logging.getLogger(__name__)


def setup_global_exception_handling(service_name: str, app: FastAPI) -> None:
    """Set up global exception handling for the FastAPI app."""

    @app.exception_handler(ConfigurationException)
    async def configuration_exception_handler(
        request: Request, exc: ConfigurationException
    ):
        logger.error("Configuration error: %s", exc.message, exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "A server configuration error occurred."},
        )

    @app.exception_handler(UmbraException)
    async def umbra_exception_handler(request: Request, exc: UmbraException):
        logger.error("Unhandled custom exception: %s", exc.message, exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An unexpected internal error occurred."},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled generic exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An unexpected server error occurred."},
        )

    logger.info("Custom exception handlers added.")


# Backward compatibility shim for legacy imports
def add_exception_handlers(app: FastAPI, service_name: str | None = None) -> None:
    """Legacy alias. Prefer setup_global_exception_handling.

    Some older modules import add_exception_handlers(app, ...). Keep this
    thin wrapper to avoid ImportError in legacy paths.
    """
    setup_global_exception_handling(service_name or "application", app)
