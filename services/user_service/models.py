# microservices/user-service/models.py

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
import uuid

from src.core.enums import UserRole, Environment
from src.data_engineering.database_models import Base

class ServiceUser(Base):
    """
    Enhanced user model using enums for role management
    """
    __tablename__ = 'service_users'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    # Use SQLAlchemy Enum for role management
    role = Column(
        Enum(UserRole, name='user_role_enum'), 
        nullable=False, 
        default=UserRole.STUDENT
    )
    
    # Deployment environment tracking
    environment = Column(
        Enum(Environment, name='environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Optional: Add relationships or additional fields as needed
    profile = relationship("UserProfile", back_populates="user", uselist=False)

class UserProfile(Base):
    """
    Additional user profile information
    """
    __tablename__ = 'user_profiles'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('service_users.id'), nullable=False)
    
    first_name = Column(String)
    last_name = Column(String)
    bio = Column(String)
    
    user = relationship("ServiceUser", back_populates="profile")
