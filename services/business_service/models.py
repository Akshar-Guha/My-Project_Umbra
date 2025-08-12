# microservices/business-service/models.py

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from src.core.enums import Environment
from src.data_engineering.database_models import Base

class Business(Base):
    """
    Enhanced business model with enum-based environment tracking
    """
    __tablename__ = 'businesses'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String)
    
    # Deployment environment tracking
    environment = Column(
        Enum(Environment, name='business_environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    # Business metadata
    industry = Column(String)
    size = Column(String)
    founded_year = Column(Integer)
    
    # Financial information
    annual_revenue = Column(Float)
    employee_count = Column(Integer)
    
    # Contact information
    email = Column(String)
    phone = Column(String)
    website = Column(String)
    
    # Metadata tracking
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Optional: Structured metadata
    metadata = Column(JSONB, default={})
    
    # Relationships
    locations = relationship("BusinessLocation", back_populates="business")
    partnerships = relationship("BusinessPartnership", back_populates="business")

class BusinessLocation(Base):
    """
    Locations associated with a business
    """
    __tablename__ = 'business_locations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), ForeignKey('businesses.id'), nullable=False)
    
    address = Column(String, nullable=False)
    city = Column(String)
    state = Column(String)
    country = Column(String)
    postal_code = Column(String)
    
    is_headquarters = Column(Boolean, default=False)
    
    business = relationship("Business", back_populates="locations")

class BusinessPartnership(Base):
    """
    Partnerships and collaborations
    """
    __tablename__ = 'business_partnerships'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), ForeignKey('businesses.id'), nullable=False)
    
    partner_name = Column(String, nullable=False)
    partnership_type = Column(String)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True), nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    business = relationship("Business", back_populates="partnerships")