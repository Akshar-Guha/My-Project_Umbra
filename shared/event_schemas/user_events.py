"""
User-related event schemas.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class UserCreatedEvent(BaseModel):
    """Event published when a user is created."""
    id: str
    username: str
    email: str
    source: str = "api"
    created_at: Optional[datetime] = None


class UserUpdatedEvent(BaseModel):
    """Event published when a user is updated."""
    id: str
    username: Optional[str] = None
    email: Optional[str] = None
    updated_at: Optional[datetime] = None


class UserDeletedEvent(BaseModel):
    """Event published when a user is deleted."""
    id: str
    username: str
    deleted_at: Optional[datetime] = None
