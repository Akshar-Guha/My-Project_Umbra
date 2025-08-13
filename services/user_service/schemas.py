# microservices/user-service/schemas.py

from pydantic import BaseModel, EmailStr, Field
from pydantic.functional_validators import field_validator
from pydantic.config import ConfigDict
from typing import Optional, List
from datetime import datetime
from uuid import UUID

from src.core.enums import UserRole, Environment


class UserBase(BaseModel):
    """Base user model for shared attributes"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    role: UserRole = UserRole.STUDENT
    environment: Environment = Environment.DEVELOPMENT


class UserCreate(UserBase):
    """Schema for user creation"""
    password: str = Field(..., min_length=8)

    @field_validator('password')
    @classmethod
    def validate_password(cls, password):
        """Basic password validation"""
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return password


class UserResponse(UserBase):
    """Schema for user response, excluding sensitive information"""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class UserProfileBase(BaseModel):
    """Base profile model"""
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    bio: Optional[str] = Field(None, max_length=500)


class UserProfileCreate(UserProfileBase):
    """Schema for profile creation"""
    user_id: UUID


class UserProfileResponse(UserProfileBase):
    """Schema for profile response"""
    id: UUID
    user_id: UUID

    model_config = ConfigDict(from_attributes=True)


class UserWithProfile(UserResponse):
    """Combined user and profile information"""
    profile: Optional[UserProfileResponse] = None


class UserUpdate(BaseModel):
    """Schema for user update"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    environment: Optional[Environment] = None


class UserBulkResponse(BaseModel):
    """Schema for bulk user retrieval"""
    users: List[UserResponse]
    total_count: int
    page: int
    page_size: int


# Minimal registration schema for original React frontend
class RegisterRequest(BaseModel):
    user_identifier: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    learning_goals: Optional[str] = None
    current_skill_level: Optional[str] = None
    preferred_learning_style: Optional[str] = None
    time_availability: Optional[str] = None
    career_field: Optional[str] = None


class RegisterResponse(BaseModel):
    id: UUID
    user_identifier: str
