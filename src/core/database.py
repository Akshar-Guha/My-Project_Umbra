import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

from src.core.config import settings

# Set up logging
logger = logging.getLogger(__name__)

# A central declarative base for all ORM models
# All models across all services should inherit from this Base.
Base = declarative_base()

# A dictionary to hold the engines and session makers for each service
_engines = {
    "user": create_async_engine(settings.USER_SERVICE_DATABASE_URL, pool_pre_ping=True),
    "course": create_async_engine(
        settings.COURSE_SERVICE_DATABASE_URL, pool_pre_ping=True
    ),
    "recommendation": create_async_engine(
        settings.RECOMMENDATION_SERVICE_DATABASE_URL, pool_pre_ping=True
    ),
    "business": create_async_engine(
        settings.BUSINESS_SERVICE_DATABASE_URL, pool_pre_ping=True
    ),
    "notification": create_async_engine(
        settings.NOTIFICATION_SERVICE_DATABASE_URL, pool_pre_ping=True
    ),
}

_session_makers = {
    "user": sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engines["user"],
        class_=AsyncSession,
    ),
    "course": sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engines["course"],
        class_=AsyncSession,
    ),
    "recommendation": sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engines["recommendation"],
        class_=AsyncSession,
    ),
    "business": sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engines["business"],
        class_=AsyncSession,
    ),
    "notification": sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=_engines["notification"],
        class_=AsyncSession,
    ),
}


def get_session_maker(service_name: str) -> sessionmaker:
    """Returns the session maker for the specified service."""
    session_maker = _session_makers.get(service_name)
    if not session_maker:
        raise ValueError(f"No database session maker found for service: {service_name}")
    return session_maker


async def get_db(service_name: str):
    """
    FastAPI dependency to get a database session for a specific service.

    This ensures that each request gets a dedicated session, and that the
    session is properly closed after the request is complete.
    """
    session_maker = get_session_maker(service_name)
    async with session_maker() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error in service '{service_name}': {e}")
            raise
        finally:
            await session.close()


async def create_all_tables():
    """Utility function to create all tables for all services."""
    logger.info("Initializing database tables for all services...")
    for service_name, engine in _engines.items():
        async with engine.begin() as conn:
            logger.info(f"Creating tables for service: {service_name}...")
            await conn.run_sync(Base.metadata.create_all)
    logger.info("Database table initialization complete.")
