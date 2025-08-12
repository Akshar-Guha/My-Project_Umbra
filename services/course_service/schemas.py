# microservices/course-service/schemas.py

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from src.core.enums import CourseStatus, Environment

class CourseBase(BaseModel):
    """Base course model for shared attributes"""
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    
    # Enum-based status and environment
    status: CourseStatus = CourseStatus.DRAFT
    environment: Environment = Environment.DEVELOPMENT
    
    # Additional metadata
    category: Optional[str] = None
    difficulty_level: Optional[str] = None
    price: float = 0.0
    instructor_id: UUID

class CourseCreate(CourseBase):
    """Schema for course creation"""
    @validator('title')
    def validate_title(cls, title):
        """Basic title validation"""
        if len(title) < 3:
            raise ValueError("Course title must be at least 3 characters long")
        return title

class CourseResponse(CourseBase):
    """Schema for course response"""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    metadata: Optional[Dict[str, Any]] = {}

    class Config:
        orm_mode = True

class CourseSectionBase(BaseModel):
    """Base course section model"""
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    order: Optional[int] = None

class CourseSectionCreate(CourseSectionBase):
    """Schema for course section creation"""
    course_id: UUID

class CourseSectionResponse(CourseSectionBase):
    """Schema for course section response"""
    id: UUID
    course_id: UUID

    class Config:
        orm_mode = True

class CourseLessonBase(BaseModel):
    """Base course lesson model"""
    title: str = Field(..., min_length=3, max_length=200)
    content: Optional[str] = None
    is_preview: bool = False

class CourseLessonCreate(CourseLessonBase):
    """Schema for course lesson creation"""
    section_id: UUID

class CourseLessonResponse(CourseLessonBase):
    """Schema for course lesson response"""
    id: UUID
    section_id: UUID

    class Config:
        orm_mode = True

class CourseEnrollmentBase(BaseModel):
    """Base course enrollment model"""
    user_id: UUID
    course_id: UUID
    completed: bool = False

class CourseEnrollmentCreate(CourseEnrollmentBase):
    """Schema for course enrollment creation"""
    pass

class CourseEnrollmentResponse(CourseEnrollmentBase):
    """Schema for course enrollment response"""
    id: UUID
    enrolled_at: datetime

    class Config:
        orm_mode = True

class CourseWithSectionsResponse(CourseResponse):
    """Detailed course response with sections and lessons"""
    sections: List[CourseSectionResponse] = []

class CourseUpdate(BaseModel):
    """Schema for course update"""
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[CourseStatus] = None
    environment: Optional[Environment] = None
    category: Optional[str] = None
    difficulty_level: Optional[str] = None
    price: Optional[float] = None
    instructor_id: Optional[UUID] = None

class CourseBulkResponse(BaseModel):
    """Schema for bulk course retrieval"""
    courses: List[CourseResponse]
    total_count: int
    page: int
    page_size: int
