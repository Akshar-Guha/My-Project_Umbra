import logging
import os
from datetime import datetime, timedelta

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from uuid import UUID
from jose import jwt

from shared.event_broker import EventBroker
from shared.exception_handlers import setup_global_exception_handling
from shared.hooks_system import hooks as hook_manager
from src.core.config import settings
from src.core.logging_config import setup_logging

from services.user_service.crud import (
    create_user,
    delete_user,
    get_user,
    get_user_by_username,
    get_users,
    update_user,
    verify_password,
)
from sqlalchemy.exc import IntegrityError
from services.user_service.database import engine, get_db
from services.user_service.models import Base
from services.user_service.schemas import (
    UserCreate,
    UserResponse,
    UserUpdate,
    RegisterRequest,
    RegisterResponse,
)

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="User Service",
    description="Manages user-related operations in the Umbra Educational Platform",
    version=settings.API_VERSION,
)

# Basic JWT config for development
JWT_SECRET_KEY = os.getenv("USER_SERVICE_JWT_SECRET", "dev-user-service-secret-key")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

@app.on_event("startup")
def on_startup():
    # Create the database tables if they don't exist
    Base.metadata.create_all(bind=engine)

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
event_broker = EventBroker(settings.RABBITMQ_URL or "")



@app.on_event("startup")
async def startup_event():
    """Connect to event broker on startup if configured."""
    try:
        if settings.RABBITMQ_URL:
            await event_broker.connect()
            logger.info("Event broker connected successfully")
        logger.info("User service started successfully")
    except Exception as e:
        # Do not block service startup if broker is unavailable in development
        logger.error(f"Failed to start user service: {e}")
        logger.warning("Continuing without event broker connection. Messaging features will be disabled.")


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

    broker_ok = (not settings.RABBITMQ_URL) or event_broker.is_connected()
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
        # Publish event for downstream consumers
        try:
            if event_broker.is_connected():
                await event_broker.publish_event(
                    event_name="user.created",
                    payload={
                        "id": str(db_user.id),
                        "username": db_user.username,
                        "email": db_user.email,
                    },
                    exchange_name="umbra_events",
                )
        except Exception as e:
            logger.warning(f"Failed to publish user.created event: {e}")
        return db_user
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Minimal registration endpoint to support React frontend
@app.post("/register", response_model=RegisterResponse)
async def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a user with only identifier and password."""
    # Pre-check for duplicates to return a friendly error
    existing = get_user_by_username(db, payload.user_identifier)
    if existing is not None:
        raise HTTPException(status_code=409, detail="Username already exists")

    try:
        user = UserCreate(
            username=payload.user_identifier,
            email=f"{payload.user_identifier}@gmail.com",
            password=payload.password,
        )
        db_user = create_user(db=db, user=user)
        logger.info(f"Registered user with ID: {db_user.id}")
        # Publish event for registration
        try:
            if event_broker.is_connected():
                await event_broker.publish_event(
                    event_name="user.created",
                    payload={
                        "id": str(db_user.id),
                        "username": db_user.username,
                        "email": db_user.email,
                        "source": "registration",
                    },
                    exchange_name="umbra_events",
                )
        except Exception as e:
            logger.warning(f"Failed to publish user.created event: {e}")
        return RegisterResponse(id=db_user.id, user_identifier=db_user.username)
    except IntegrityError:
        # Race with another request or duplicate email
        db.rollback()
        raise HTTPException(status_code=409, detail="User with same username or email exists")
    except HTTPException:
        # Re-raise explicit HTTP errors untouched
        raise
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


# Authentication (OAuth2 password flow)
@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": user.username, "exp": expire}
    token = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}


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

