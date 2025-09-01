"""
Course-related event schemas.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CourseCreatedEvent(BaseModel):
    """Event published when a course is created."""
    id: str
    title: str
    url: str
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = None
    created_at: Optional[datetime] = None


class CourseUpdatedEvent(BaseModel):
    """Event published when a course is updated."""
    id: str
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = None
    updated_at: Optional[datetime] = None


class CourseDeletedEvent(BaseModel):
    """Event published when a course is deleted."""
    id: str
    title: str
    deleted_at: Optional[datetime] = None
