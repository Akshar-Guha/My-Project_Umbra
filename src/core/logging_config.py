import logging.config
import sys
from contextvars import ContextVar

from src.core.config import settings

# Context variables for request/user tracking
request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)
user_id_var: ContextVar[str | None] = ContextVar("user_id", default=None)


# Define a custom JSON formatter
class JsonFormatter(logging.Formatter):
    def format(self, record):
        # Create a dictionary with the log record's attributes
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "name": record.name,
            "pathname": record.pathname,
            "lineno": record.lineno,
        }
        # Enrich with context vars when available
        try:
            rid = request_id_var.get()
            uid = user_id_var.get()
            if rid:
                log_record["request_id"] = rid
            if uid:
                log_record["user_id"] = uid
        except Exception:
            pass
        # Add exception info if it exists
        if record.exc_info:
            log_record["exc_info"] = self.formatException(record.exc_info)
        return str(log_record)


LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "json": {
            "()": JsonFormatter,
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "stream": sys.stdout,
            "formatter": "default",
        },
        "json_console": {
            "class": "logging.StreamHandler",
            "stream": sys.stdout,
            "formatter": "json",
        },
    },
    "loggers": {
        "uvicorn": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "fastapi": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "sqlalchemy": {
            "handlers": ["console"],
            "level": "WARNING",  # Set to INFO to see SQL queries
            "propagate": False,
        },
        "shared": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
    "root": {
        "level": settings.LOG_LEVEL.upper(),
        "handlers": ["console"],  # Default to console
    },
}


def setup_logging():
    """Apply the logging configuration."""
    # Use JSON logging in production, otherwise use the default
    if settings.ENVIRONMENT == "production":
        LOGGING_CONFIG["root"]["handlers"] = ["json_console"]
        LOGGING_CONFIG["loggers"]["uvicorn"]["handlers"] = ["json_console"]
        LOGGING_CONFIG["loggers"]["fastapi"]["handlers"] = ["json_console"]
        LOGGING_CONFIG["loggers"]["sqlalchemy"]["handlers"] = ["json_console"]

    logging.config.dictConfig(LOGGING_CONFIG)
    logging.info("Logging configured.")
