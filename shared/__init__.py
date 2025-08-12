"""
Shared Module Initialization

This file makes the 'shared' directory a Python package and exposes
its public API. By importing key components here, they can be accessed
directly from the 'shared' package, simplifying imports in the services
that use them.
"""

from .ssl_config import (
    add_ssl_security_headers,
    get_ssl_enabled_uvicorn_config
)
from .logging_config import (
    setup_service_logging,
    log_execution_time,
    log_database_operation,
)
from .cors import setup_cors
from .exceptions import (
    UmbraException,
    ResourceNotFoundError,
    BusinessLogicError,
)

__all__ = [
    # SSL configuration
    "get_ssl_enabled_uvicorn_config",
    "add_ssl_security_headers",
    # CORS configuration
    "setup_cors",
    # Logging configuration
    "setup_service_logging",
    "log_execution_time",
    "log_database_operation",
    # Exceptions
    "UmbraException",
    "ResourceNotFoundError",
    "BusinessLogicError",
]
