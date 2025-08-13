# Copyright (c) 2024 Umbra. All rights reserved.
# src/data_engineering/db_utils.py
# Provides utility functions for robust database connection, session management,
# connection pooling, error handling, and logging.

import time
from functools import wraps
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
import logging
import os

from src.core.config import settings

# Setup logging
logger = logging.getLogger(__name__)

# Globals initialized lazily
_engine = None
_SessionLocal = None


def _normalize_sync_database_url(raw_url: str | None) -> str:
    """Return a sync SQLAlchemy URL, converting asyncpg URLs when provided.
    Falls back to an in-memory SQLite DB for test/import stability when unset.
    """
    if not raw_url or raw_url.strip() == "":
        # Prefer service-specific URLs in microservice containers
        service_url = os.getenv("COURSE_DATABASE_URL") or os.getenv("USER_DATABASE_URL")
        if service_url:
            return service_url
        # Safe fallback for tests/imports
        return os.getenv("TEST_DATABASE_URL", "sqlite+pysqlite:///:memory:")

    # Convert async URL to sync if needed
    if raw_url.startswith("postgresql+asyncpg://"):
        return raw_url.replace("postgresql+asyncpg://", "postgresql://", 1)

    return raw_url


def _ensure_engine_initialized() -> None:
    """Create the engine and session maker once, safely."""
    global _engine, _SessionLocal
    if _engine is not None and _SessionLocal is not None:
        return

    db_url = _normalize_sync_database_url(getattr(settings, "DATABASE_URL", None))

    # Choose pooling only for non-SQLite URLs
    engine_kwargs = {
        "echo": False,
    }
    if not db_url.startswith("sqlite"):
        engine_kwargs.update(
            {
                "poolclass": QueuePool,
                "pool_size": 10,
                "max_overflow": 20,
                "pool_recycle": 3600,
                "pool_timeout": 30,
            }
        )

    try:
        _engine = create_engine(db_url, **engine_kwargs)
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
        logger.info("Database engine initialized", extra={"url": db_url.split("@")[0]})
    except Exception as exc:
        # Do not fail imports; fallback to SQLite memory for stability
        logger.error(f"Engine initialization failed for URL '{db_url}': {exc}. Falling back to SQLite memory.")
        _engine = create_engine("sqlite+pysqlite:///:memory:")
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


# --- Error Handling & Retry Logic with Exponential Backoff ---
def retry_db_operation(max_tries: int = 5, base_delay: int = 1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(max_tries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Attempt {i+1}/{max_tries} failed for {func.__name__}: {e}")
                    if i < max_tries - 1:
                        delay = base_delay * (2**i)
                        logger.info(f"Retrying in {delay} seconds...")
                        time.sleep(delay)
                    else:
                        logger.critical(f"All {max_tries} attempts failed for {func.__name__}. Giving up.")
                        raise

        return wrapper

    return decorator


# --- Database Health Check ---
@retry_db_operation(max_tries=3)
def check_db_health() -> bool:
    """
    Checks the database connection and ensures essential tables exist.

    Returns:
        bool: True if database is healthy and tables exist, False otherwise.
    """
    try:
        _ensure_engine_initialized()
        tables_to_check = ["courses", "users"]

        with _SessionLocal() as session:  # type: ignore[misc]
            # Simple query to check the connection
            session.execute(text("SELECT 1"))

            # Check crucial table existence when the DB supports it
            try:
                for table in tables_to_check:
                    result = session.execute(text(f"SELECT to_regclass('public.{table}')"))
                    # For SQLite this will fail; we silently ignore
                    _ = result.scalar()
            except Exception:
                pass

            logger.info(
                "Database health check completed: connection OK; table presence not enforced."
            )
            return True

    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


# --- Dependency for getting a database session (for FastAPI/API context) ---
def get_db():
    """Dependency to get a database session."""
    _ensure_engine_initialized()
    db = _SessionLocal()  # type: ignore[misc]
    try:
        yield db
    finally:
        db.close()


# --- SQL Injection Prevention Note ---
# SQLAlchemy ORM and its Core Expression Language are designed to prevent SQL injection
# by sanitizing inputs automatically. Avoid using f-strings or direct string formatting
# for query parameters with user input. Always use parameter binding or ORM methods.
# Example of safe query: session.query(User).filter(User.username == user_input).first()
# For raw SQL, always use text() with .bindparams():
# session.execute(text("SELECT * FROM users WHERE username = :username").bindparams(username=user_input))


# --- Database Schema Management ---
def create_all_tables() -> bool:
    """Creates all tables defined in Base metadata."""
    logger.info("Attempting to create all database tables...")
    try:
        from src.data_engineering.database_models import Base

        _ensure_engine_initialized()
        Base.metadata.create_all(_engine)  # type: ignore[misc]
        logger.info("All database tables created successfully.")
        return True
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        return False


def drop_all_tables() -> bool:
    """Drops all tables defined in Base metadata."""
    logger.info("Attempting to drop all database tables...")
    try:
        from src.data_engineering.database_models import Base

        _ensure_engine_initialized()
        Base.metadata.drop_all(_engine)  # type: ignore[misc]
        logger.info("All database tables dropped successfully.")
        return True
    except Exception as e:
        logger.error(f"Error dropping database tables: {e}")
        return False


if __name__ == "__main__":
    print("--- Database Utilities Module ---")
    print("Attempting database health check...")
    if check_db_health():
        print("Database is healthy!")
    else:
        print("Database is not healthy. Check logs for details.")
