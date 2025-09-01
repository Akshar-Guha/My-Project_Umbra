import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import from src
from src.core.config import settings
from src.core.logging_config import setup_logging
from shared.event_broker import EventBroker
from tenacity import retry, stop_after_delay, wait_fixed
from shared.hooks_system import hooks as hook_manager
from shared.exception_handlers import setup_global_exception_handling, add_exception_handlers
from services.notification_service.database import engine

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Notification Service",
    description="Manages notification-related operations in the Umbra Educational Platform",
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

# Add exception handlers (use legacy-friendly wrapper)
add_exception_handlers(app, service_name="notification-service")

# Event broker and hooks setup
event_broker = EventBroker(settings.RABBITMQ_URL)

@retry(stop=stop_after_delay(20), wait=wait_fixed(2), reraise=False)
async def _connect_broker_with_retry():
    await event_broker.connect()
    logger.info("Event broker connected successfully")


@app.on_event("startup")
async def startup_event():
    try:
        await _connect_broker_with_retry()
        # Subscribe to user events to send notifications
        if event_broker.is_connected():
            async def _on_event(routing_key: str, payload: dict) -> None:
                try:
                    logger.info(f"Notification handler processing {routing_key}: {payload}")
                    # Example side-effect: log welcome; extend to email/SMS provider
                    if routing_key == "user.created":
                        logger.info(f"Welcome notification scheduled for {payload.get('email')}")
                except Exception as e:
                    logger.error(f"Notification handler error: {e}")

            await event_broker.subscribe(
                queue_name="notification_service_queue",
                routing_keys=["user.created"],
                exchange_name="umbra_events",
                on_event=_on_event,
            )
    except Exception as e:
        logger.warning(f"Broker not available, continuing without it: {e}")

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
    return {"status": "healthy", "service": "notification-service"}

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
        "service": "notification-service",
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
