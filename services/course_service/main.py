#!/usr/bin/env python3

"""
Main application file for the Course Service.

This service handles all operations related to courses, including
creation, retrieval, and handling of related events.
Follows user service coding practices with MCP integration.
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import from src
from src.core.config import settings
from src.core.logging_config import setup_logging
from src.api.v1.endpoints import courses
from shared.event_broker import EventBroker
from shared.hooks_system import HookManager
from shared.exception_handlers import add_exception_handlers
from .database import engine

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Course Service",
    description="Manages course-related operations in the Umbra Educational Platform",
    version=settings.API_VERSION,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add exception handlers
add_exception_handlers(app)

# Include routers
app.include_router(courses.router, prefix="/courses", tags=["courses"])

# Event broker and hooks setup
event_broker = EventBroker(settings.RABBITMQ_URL)
hook_manager = HookManager()

@app.on_event("startup")
async def startup_event():
    try:
        await event_broker.connect()
        logger.info("Event broker connected successfully")
    except Exception as e:
        logger.error(f"Failed to connect to event broker: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    try:
        await event_broker.close()
        logger.info("Event broker connection closed")
    except Exception as e:
        logger.error(f"Error closing event broker connection: {e}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for service monitoring."""
    return {"status": "healthy", "service": "course-service"}

# Readiness endpoint
@app.get("/ready")
def readiness_check():
    """Readiness probe: verifies DB and broker connectivity."""
    db_ok = False
    try:
        with engine.connect() as _:
            pass
        db_ok = True
    except Exception as e:
        logger.error(f"DB readiness check failed: {e}")

    broker_ok = event_broker.is_connected()
    status = "ready" if db_ok and broker_ok else "not_ready"
    return {
        "status": status,
        "db": db_ok,
        "broker": broker_ok,
        "service": "course-service",
        "version": settings.API_VERSION,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=settings.ENVIRONMENT == "development"
    )
