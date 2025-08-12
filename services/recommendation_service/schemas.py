# microservices/recommendation-service/schemas.py

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from src.core.enums import (
    Environment, 
    RecommendationType, 
    ModelType
)

class RecommendationBase(BaseModel):
    """Base recommendation model for shared attributes"""
    user_id: UUID
    target_id: UUID
    target_type: str
    
    # Enum-based recommendation type and environment
    recommendation_type: RecommendationType = RecommendationType.PERSONALIZED
    environment: Environment = Environment.DEVELOPMENT
    
    # Scoring attributes
    relevance_score: Optional[float] = 0.0
    confidence_score: Optional[float] = 0.0

class RecommendationCreate(RecommendationBase):
    """Schema for recommendation creation"""
    @validator('relevance_score')
    def validate_relevance_score(cls, score):
        """Validate relevance score range"""
        if score is not None and (score < 0 or score > 1):
            raise ValueError("Relevance score must be between 0 and 1")
        return score

class RecommendationResponse(RecommendationBase):
    """Schema for recommendation response"""
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    metadata: Optional[Dict[str, Any]] = {}

    class Config:
        orm_mode = True

class RecommendationModelBase(BaseModel):
    """Base recommendation model configuration"""
    name: str = Field(..., min_length=2, max_length=200)
    version: str
    
    # Enum-based model type and environment
    model_type: ModelType = ModelType.RECOMMENDATION
    environment: Environment = Environment.DEVELOPMENT
    
    # Performance metrics
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None

class RecommendationModelCreate(RecommendationModelBase):
    """Schema for recommendation model creation"""
    training_date: Optional[datetime] = None
    hyperparameters: Optional[Dict[str, Any]] = {}

class RecommendationModelResponse(RecommendationModelBase):
    """Schema for recommendation model response"""
    id: UUID
    training_date: Optional[datetime]
    is_active: bool = True
    hyperparameters: Optional[Dict[str, Any]] = {}
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True

class UserRecommendationPreferenceBase(BaseModel):
    """Base user recommendation preference model"""
    user_id: UUID
    preferred_categories: List[str] = []
    excluded_categories: List[str] = []
    
    # Recommendation type preferences using enum
    preferred_recommendation_types: List[RecommendationType] = [
        RecommendationType.PERSONALIZED
    ]

class UserRecommendationPreferenceCreate(UserRecommendationPreferenceBase):
    """Schema for user recommendation preference creation"""
    pass

class UserRecommendationPreferenceResponse(UserRecommendationPreferenceBase):
    """Schema for user recommendation preference response"""
    id: UUID
    is_active: bool = True
    last_updated: Optional[datetime]

    class Config:
        orm_mode = True

class RecommendationUpdate(BaseModel):
    """Schema for recommendation update"""
    recommendation_type: Optional[RecommendationType] = None
    environment: Optional[Environment] = None
    relevance_score: Optional[float] = None
    confidence_score: Optional[float] = None

class RecommendationBulkResponse(BaseModel):
    """Schema for bulk recommendation retrieval"""
    recommendations: List[RecommendationResponse]
    total_count: int
    page: int
    page_size: int
