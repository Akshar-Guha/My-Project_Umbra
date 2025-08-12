# microservices/business-service/schemas.py

from pydantic import BaseModel, Field, validator, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from src.core.enums import Environment

class BusinessBase(BaseModel):
    """Base business model for shared attributes"""
    name: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    
    # Enum-based environment
    environment: Environment = Environment.DEVELOPMENT
    
    # Business metadata
    industry: Optional[str] = None
    size: Optional[str] = None
    founded_year: Optional[int] = None
    
    # Financial information
    annual_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    
    # Contact information
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None

class BusinessCreate(BusinessBase):
    """Schema for business creation"""
    @validator('name')
    def validate_name(cls, name):
        """Basic name validation"""
        if len(name) < 2:
            raise ValueError("Business name must be at least 2 characters long")
        return name

class BusinessResponse(BusinessBase):
    """Schema for business response"""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    metadata: Optional[Dict[str, Any]] = {}

    class Config:
        orm_mode = True

class BusinessLocationBase(BaseModel):
    """Base business location model"""
    address: str = Field(..., min_length=3, max_length=500)
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    is_headquarters: bool = False

class BusinessLocationCreate(BusinessLocationBase):
    """Schema for business location creation"""
    business_id: UUID

class BusinessLocationResponse(BusinessLocationBase):
    """Schema for business location response"""
    id: UUID
    business_id: UUID

    class Config:
        orm_mode = True

class BusinessPartnershipBase(BaseModel):
    """Base business partnership model"""
    partner_name: str = Field(..., min_length=2, max_length=200)
    partnership_type: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: bool = True

class BusinessPartnershipCreate(BusinessPartnershipBase):
    """Schema for business partnership creation"""
    business_id: UUID

class BusinessPartnershipResponse(BusinessPartnershipBase):
    """Schema for business partnership response"""
    id: UUID
    business_id: UUID

    class Config:
        orm_mode = True

class BusinessWithLocationsResponse(BusinessResponse):
    """Detailed business response with locations"""
    locations: List[BusinessLocationResponse] = []

class BusinessWithPartnershipsResponse(BusinessResponse):
    """Detailed business response with partnerships"""
    partnerships: List[BusinessPartnershipResponse] = []

class BusinessUpdate(BaseModel):
    """Schema for business update"""
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    environment: Optional[Environment] = None
    
    # Optional update fields
    industry: Optional[str] = None
    size: Optional[str] = None
    founded_year: Optional[int] = None
    annual_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    
    # Contact information
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None

class BusinessBulkResponse(BaseModel):
    """Schema for bulk business retrieval"""
    businesses: List[BusinessResponse]
    total_count: int
    page: int
    page_size: int
