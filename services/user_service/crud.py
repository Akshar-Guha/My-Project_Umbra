# services/user_service/crud.py

from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional

from services.user_service import models
from services.user_service import schemas
from passlib.context import CryptContext

# Initialize password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_user(db: Session, user_id: UUID):
    return (
        db.query(models.ServiceUser)
        .filter(models.ServiceUser.id == user_id)
        .first()
    )


def get_user_by_email(db: Session, email: str):
    return (
        db.query(models.ServiceUser)
        .filter(models.ServiceUser.email == email)
        .first()
    )


def get_user_by_username(db: Session, username: str):
    return (
        db.query(models.ServiceUser)
        .filter(models.ServiceUser.username == username)
        .first()
    )


def create_user(db: Session, user: schemas.UserCreate):
    # Allow email to be optional for minimal registration flow
    email: str = user.email or f"{user.username}@local.test"
    hashed_password = get_password_hash(user.password)
    # Do not pass role/environment when not provided so model defaults apply
    db_user = models.ServiceUser(
        username=user.username,
        email=email,
        hashed_password=hashed_password,
    )
    if getattr(user, "role", None) is not None:
        db_user.role = user.role
    if getattr(user, "environment", None) is not None:
        db_user.environment = user.environment
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_users(
    db: Session, skip: int = 0, limit: int = 100
) -> List[models.ServiceUser]:
    return db.query(models.ServiceUser).offset(skip).limit(limit).all()


def update_user(
    db: Session, user_id: UUID, user: schemas.UserUpdate
) -> Optional[models.ServiceUser]:
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    # Update provided fields only
    if user.username is not None:
        db_user.username = user.username
    if user.email is not None:
        db_user.email = user.email
    if user.role is not None:
        db_user.role = user.role
    if user.environment is not None:
        db_user.environment = user.environment
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: UUID) -> bool:
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    db.delete(db_user)
    db.commit()
    return True
