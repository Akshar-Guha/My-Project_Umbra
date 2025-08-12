# microservices/recommendation-service/models.py

from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from src.core.enums import (
    Environment, 
    RecommendationType, 
    ModelType
)
from src.data_engineering.database_models import Base

class Recommendation(Base):
    """
    Enhanced recommendation model with enum-based tracking
    """
    __tablename__ = 'recommendations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    
    # Enum-based recommendation type and environment
    recommendation_type = Column(
        Enum(RecommendationType, name='recommendation_type_enum'), 
        nullable=False, 
        default=RecommendationType.PERSONALIZED
    )
    
    environment = Column(
        Enum(Environment, name='recommendation_environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    # Recommendation details
    target_id = Column(UUID(as_uuid=True), nullable=False)
    target_type = Column(String, nullable=False)
    
    # Scoring and relevance
    relevance_score = Column(Float, default=0.0)
    confidence_score = Column(Float, default=0.0)
    
    # Metadata tracking
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Optional: Structured metadata
    metadata = Column(JSONB, default={})

class RecommendationModel(Base):
    """
    Machine learning models used for recommendations
    """
    __tablename__ = 'recommendation_models'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Enum-based model type and environment
    model_type = Column(
        Enum(ModelType, name='recommendation_model_type_enum'), 
        nullable=False, 
        default=ModelType.RECOMMENDATION
    )
    
    environment = Column(
        Enum(Environment, name='model_environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    name = Column(String, nullable=False)
    version = Column(String, nullable=False)
    
    # Model performance metrics
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    
    # Training metadata
    training_date = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    
    # Optional: Model configuration
    hyperparameters = Column(JSONB, default={})
    
    # Metadata tracking
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class UserRecommendationPreference(Base):
    """
    User preferences for recommendations
    """
    __tablename__ = 'user_recommendation_preferences'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    
    # Preference categories
    preferred_categories = Column(JSONB, default=[])
    excluded_categories = Column(JSONB, default=[])
    
    # Recommendation type preferences
    preferred_recommendation_types = Column(
        JSONB, 
        default=[RecommendationType.PERSONALIZED.value]
    )
    
    # Tracking and metadata
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
