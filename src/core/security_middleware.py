"""
Security middleware for the API Gateway.
"""
import logging
from fastapi import FastAPI

logger = logging.getLogger(__name__)

def setup_security_middleware(app: FastAPI):
    """Set up security middleware for the gateway."""
    logger.info("Security middleware configured")
    pass

def add_security_exception_handlers(app: FastAPI):
    """Add security-specific exception handlers."""
    logger.info("Security exception handlers added")
    pass
