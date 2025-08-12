# services/course_service/models.py

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from src.core.enums import CourseStatus, Environment
from src.data_engineering.database_models import Base

class ServiceCourse(Base):
    """
    Enhanced course model using enums for status management
    """
    __tablename__ = 'service_courses'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    description = Column(String)
    
    # Use SQLAlchemy Enum for course status
    status = Column(
        Enum(CourseStatus, name='course_status_enum'), 
        nullable=False, 
        default=CourseStatus.DRAFT
    )
    
    # Deployment environment tracking
    environment = Column(
        Enum(Environment, name='environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    # Additional course metadata
    instructor_id = Column(UUID(as_uuid=True), nullable=False)
    category = Column(String)
    difficulty_level = Column(String)
    price = Column(Float, default=0.0)
    
    # Metadata tracking
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Optional: Structured metadata
    metadata = Column(JSONB, default={})
    
    # Relationships
    sections = relationship("CourseSection", back_populates="course")
    enrollments = relationship("CourseEnrollment", back_populates="course")

class CourseSection(Base):
    """
    Sections within a course
    """
    __tablename__ = 'course_sections'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id = Column(UUID(as_uuid=True), ForeignKey('service_courses.id'), nullable=False)
    
    title = Column(String, nullable=False)
    description = Column(String)
    order = Column(Integer)
    
    course = relationship("ServiceCourse", back_populates="sections")
    lessons = relationship("CourseLesson", back_populates="section")

class CourseLesson(Base):
    """
    Individual lessons within a course section
    """
    __tablename__ = 'course_lessons'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    section_id = Column(UUID(as_uuid=True), ForeignKey('course_sections.id'), nullable=False)
    
    title = Column(String, nullable=False)
    content = Column(String)
    is_preview = Column(Boolean, default=False)
    
    section = relationship("CourseSection", back_populates="lessons")

class CourseEnrollment(Base):
    """
    Course enrollment tracking
    """
    __tablename__ = 'course_enrollments'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    course_id = Column(UUID(as_uuid=True), ForeignKey('service_courses.id'), nullable=False)
    
    enrolled_at = Column(DateTime(timezone=True), server_default=func.now())
    completed = Column(Boolean, default=False)
    
    course = relationship("ServiceCourse", back_populates="enrollments")
