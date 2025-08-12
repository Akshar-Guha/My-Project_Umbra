"""
Umbra Educational Data Platform - Core Package.

This package provides the core functionality for the Umbra Educational
Platform, including data engineering, API management, machine learning
services, and utilities.

It defines the public API for the `src` module, exposing key components
like configuration, database connections, and logging setup.
"""
__version__ = "1.0.0"
__author__ = "Umbra Educational Platform Team"
__email__ = "support@umbraedu.com"

from .core.config import settings
from .core.database import get_db
from .core.logging_config import setup_logging

__all__ = [
    "settings",
    "get_db",
    "setup_logging",
    "check_version",
    "validate_configuration",
    "ConfigurationError",
]


class ConfigurationError(Exception):
    """Custom exception for configuration-related errors."""

    pass


def check_version() -> str:
    """Return the current version of the platform."""
    return __version__


def validate_configuration() -> None:
    """
    Validate the core application configuration.

    Raises:
        ConfigurationError: If a critical setting is missing or invalid.
    """
    if not getattr(settings, "app_name", None):
        raise ConfigurationError("Config validation failed: 'app_name' is not set.")

    if not getattr(settings, "secret_key", None):
        raise ConfigurationError(
            "Config validation failed: 'secret_key' is not set."
        )
