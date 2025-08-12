"""
Advanced logging for Umbra Platform microservices.

Provides structured logging, performance monitoring, and DB operation
tracking.
"""

import logging.config
import sys
import os
import time
import functools
import json
from typing import Optional, Dict, Any, Callable


class StructuredFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""

    def format(self, record):
        """Create a dictionary with the log record's attributes."""
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "service": getattr(record, "service_name", "unknown"),
            "logger": record.name,
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if hasattr(record, "user_id"):
            log_record["user_id"] = record.user_id
        if hasattr(record, "request_id"):
            log_record["request_id"] = record.request_id
        if hasattr(record, "execution_time"):
            log_record["execution_time_ms"] = record.execution_time
        if hasattr(record, "db_operation"):
            log_record["db_operation"] = record.db_operation

        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record)


class HumanReadableFormatter(logging.Formatter):
    """Human-readable formatter for development."""

    def format(self, record):
        """Format the log record into a human-readable string."""
        base_msg = super().format(record)

        extras = []
        if hasattr(record, "service_name"):
            extras.append(f"service={record.service_name}")
        if hasattr(record, "user_id"):
            extras.append(f"user={record.user_id}")
        if hasattr(record, "execution_time"):
            extras.append(f"time={record.execution_time:.2f}ms")
        if hasattr(record, "db_operation"):
            extras.append(f"db_op={record.db_operation}")

        if extras:
            base_msg += f" [{', '.join(extras)}]"

        return base_msg


def get_logging_config(
    service_name: str, level: str = "INFO", structured: bool = False
) -> Dict[str, Any]:
    """Get logging configuration for a service."""
    formatter_name = "structured" if structured else "human_readable"

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "human_readable": {
                "()": HumanReadableFormatter,
                "format": (
                    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "structured": {
                "()": StructuredFormatter,
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": sys.stdout,
                "formatter": formatter_name,
            },
            "file": {
                "class": "logging.FileHandler",
                "filename": f"logs/{service_name}.log",
                "formatter": formatter_name,
                "mode": "a",
            },
        },
        "loggers": {
            "uvicorn": {"handlers": ["console"], "level": "INFO"},
            "fastapi": {"handlers": ["console"], "level": "INFO"},
            "sqlalchemy.engine": {"handlers": ["console"], "level": "WARNING"},
            service_name: {
                "handlers": ["console", "file"],
                "level": level.upper(),
                "propagate": False,
            },
        },
        "root": {"level": level.upper(), "handlers": ["console"]},
    }


def setup_service_logging(
    service_name: str, level: str = "INFO", structured: bool = False
) -> logging.Logger:
    """Set up logging for a microservice."""
    os.makedirs("logs", exist_ok=True)

    environment = os.getenv("ENVIRONMENT", "development")
    use_structured = structured or environment == "production"

    config = get_logging_config(service_name, level, use_structured)
    logging.config.dictConfig(config)

    logger = logging.getLogger(service_name)

    old_factory = logging.getLogRecordFactory()

    def record_factory(*args, **kwargs):
        record = old_factory(*args, **kwargs)
        record.service_name = service_name
        return record

    logging.setLogRecordFactory(record_factory)

    logger.info(
        f"Logging configured for {service_name} "
        f"(level={level}, structured={use_structured})"
    )
    return logger


def log_execution_time(func: Callable) -> Callable:
    """Decorator to log function execution time."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger = logging.getLogger(func.__module__)
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = (end_time - start_time) * 1000  # in milliseconds
        logger.info(
            f"Function {func.__name__} executed in {execution_time:.2f}ms",
            extra={"execution_time_ms": round(execution_time, 2)},
        )
        return result

    return wrapper


def log_database_operation(operation: str) -> Callable:
    """Decorator to log database operations."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            start_time = time.time()
            logger.info(
                f"Executing DB operation: {operation}",
                extra={"db_operation": operation},
            )
            try:
                result = func(*args, **kwargs)
                exec_time = (time.time() - start_time) * 1000
                logger.info(
                    f"DB operation {operation} completed successfully",
                    extra={
                        "db_operation": operation,
                        "execution_time": round(exec_time, 2),
                    },
                )
                return result
            except Exception as e:
                exec_time = (time.time() - start_time) * 1000
                logger.error(
                    f"DB operation {operation} failed: {e}",
                    extra={
                        "db_operation": operation,
                        "execution_time": round(exec_time, 2),
                    },
                )
                raise

        return wrapper

    return decorator



def get_request_logger(
    request_id: Optional[str] = None, user_id: Optional[str] = None
) -> logging.Logger:
    """Get a logger with request context."""
    logger = logging.getLogger("request")

    class RequestAdapter(logging.LoggerAdapter):
        """A custom adapter to add context to all log messages."""

        def process(self, msg, kwargs):
            extra = kwargs.get("extra", {})
            if request_id:
                extra["request_id"] = request_id
            if user_id:
                extra["user_id"] = user_id
            kwargs["extra"] = extra
            return msg, kwargs

    return RequestAdapter(logger, {})


class PerformanceMonitor:
    """Context manager for performance monitoring."""

    def __init__(self, operation_name: str, logger: Optional[logging.Logger] = None):
        self.operation_name = operation_name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(f"Starting operation: {self.operation_name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        exec_time = (time.time() - self.start_time) * 1000

        if exc_type is None:
            self.logger.info(
                f"Operation {self.operation_name} completed successfully",
                extra={"execution_time": round(exec_time, 2)},
            )
        else:
            self.logger.error(
                f"Operation {self.operation_name} failed: {exc_val}",
                extra={"execution_time": round(exec_time, 2)},
                exc_info=True,
            )


__all__ = [
    "setup_service_logging",
    "log_execution_time",
    "log_database_operation",
    "get_request_logger",
    "PerformanceMonitor",
    "StructuredFormatter",
    "HumanReadableFormatter",
]
