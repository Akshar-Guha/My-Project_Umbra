import logging

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from uuid import UUID

from shared.event_broker import EventBroker
from shared.exception_handlers import setup_global_exception_handling
from shared.hooks_system import hooks as hook_manager
from src.core.config import settings
from src.core.logging_config import setup_logging

from .crud import create_user, delete_user, get_user, get_users, update_user
from .database import engine, get_db
from .models import Base
from .schemas import (
    UserCreate,
    UserResponse,
    UserUpdate,
    RegisterRequest,
    RegisterResponse,
)

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="User Service",
    description="Manages user-related operations in the Umbra Educational Platform",
    version=settings.API_VERSION,
)

# Add CORS middleware
# Prefer parsed list BACKEND_CORS_ORIGINS; fallback to split CORS_ORIGINS string
cors_origins = (
    settings.BACKEND_CORS_ORIGINS
    if settings.BACKEND_CORS_ORIGINS
    else [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add exception handlers
setup_global_exception_handling(service_name="user-service", app=app)

# Event broker and hooks setup
# NOTE: RabbitMQ URL is optional for dev setup
event_broker = EventBroker(settings.RABBITMQ_URL)



@app.on_event("startup")
async def startup_event():
    """Connect to event broker on startup if configured."""
    try:
        if event_broker.broker_url:
            await event_broker.connect()
            logger.info("Event broker connected successfully")
        logger.info("User service started successfully")
    except Exception as e:
        logger.error(f"Failed to start user service: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Close event broker connection on shutdown."""
    try:
        if event_broker.is_connected():
            await event_broker.close()
            logger.info("Event broker connection closed")
    except Exception as e:
        logger.error(f"Error closing event broker connection: {e}")


@app.get("/health")
async def health_check():
    """Health check endpoint for service monitoring."""
    return {
        "status": "healthy",
        "service": "user-service",
        "version": settings.API_VERSION,
    }


@app.get("/ready")
def readiness_check():
    """Readiness probe: verifies DB and broker connectivity."""
    db_ok = False
    try:
        # Attempt a simple DB connection
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        db_ok = True
    except Exception as e:
        logger.error(f"DB readiness check failed: {e}")

    broker_ok = not event_broker.broker_url or event_broker.is_connected()
    status = "ready" if db_ok and broker_ok else "not_ready"
    return {
        "status": status,
        "db": db_ok,
        "broker": broker_ok,
        "service": "user-service",
        "version": settings.API_VERSION,
    }


# User endpoints
@app.post("/users/", response_model=UserResponse)
async def create_user_endpoint(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    try:
        db_user = create_user(db=db, user=user)
        logger.info(f"Created user with ID: {db_user.id}")
        return db_user
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Minimal registration endpoint to support React frontend
@app.post("/register", response_model=RegisterResponse)
async def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a user with only identifier and password."""
    try:
        user = UserCreate(
            username=payload.user_identifier,
            email=f"{payload.user_identifier}@local.test",
            password=payload.password,
        )
        db_user = create_user(db=db, user=user)
        logger.info(f"Registered user with ID: {db_user.id}")
        return RegisterResponse(id=db_user.id, user_identifier=db_user.username)
    except Exception as e:
        logger.error(f"Error during registration: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/users/{user_id}", response_model=UserResponse)
async def read_user(user_id: UUID, db: Session = Depends(get_db)):
    """Get user by ID."""
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.get("/users/", response_model=list[UserResponse])
async def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all users with pagination."""
    users = get_users(db, skip=skip, limit=limit)
    return users


@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user_endpoint(
    user_id: UUID, user: UserUpdate, db: Session = Depends(get_db)
):
    """Update user by ID."""
    db_user = update_user(db=db, user_id=user_id, user=user)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    logger.info(f"Updated user with ID: {user_id}")
    return db_user


@app.delete("/users/{user_id}")
async def delete_user_endpoint(user_id: UUID, db: Session = Depends(get_db)):
    """Delete user by ID."""
    success = delete_user(db=db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    logger.info(f"Deleted user with ID: {user_id}")
    return {"message": "User deleted successfully"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
    )

