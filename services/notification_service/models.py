from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from src.core.enums import (
    Environment, 
    NotificationType
)
from src.data_engineering.database_models import Base

class Notification(Base):
    """
    Enhanced notification model with enum-based tracking
    """
    __tablename__ = 'notifications'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    
    # Enum-based notification type and environment
    notification_type = Column(
        Enum(NotificationType, name='notification_type_enum'), 
        nullable=False, 
        default=NotificationType.IN_APP
    )
    
    environment = Column(
        Enum(Environment, name='notification_environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    # Notification details
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    
    # Status tracking
    is_read = Column(Boolean, default=False)
    is_sent = Column(Boolean, default=False)
    
    # Delivery metadata
    recipient_email = Column(String)
    recipient_phone = Column(String)
    
    # Tracking and metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sent_at = Column(DateTime(timezone=True))
    read_at = Column(DateTime(timezone=True))
    
    # Optional: Structured metadata
    metadata = Column(JSONB, default={})

class NotificationTemplate(Base):
    """
    Notification templates for different scenarios
    """
    __tablename__ = 'notification_templates'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Enum-based template type and environment
    template_type = Column(
        Enum(NotificationType, name='template_type_enum'), 
        nullable=False, 
        default=NotificationType.IN_APP
    )
    
    environment = Column(
        Enum(Environment, name='template_environment_enum'), 
        nullable=False, 
        default=Environment.DEVELOPMENT
    )
    
    name = Column(String, nullable=False)
    subject = Column(String)
    body_template = Column(String, nullable=False)
    
    # Template metadata
    is_active = Column(Boolean, default=True)
    
    # Tracking and metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class UserNotificationPreference(Base):
    """
    User preferences for notifications
    """
    __tablename__ = 'user_notification_preferences'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    
    # Notification type preferences
    enabled_notification_types = Column(
        JSONB, 
        default=[NotificationType.IN_APP.value]
    )
    
    # Communication channel preferences
    email_notifications_enabled = Column(Boolean, default=True)
    sms_notifications_enabled = Column(Boolean, default=False)
    push_notifications_enabled = Column(Boolean, default=True)
    
    # Tracking and metadata
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True) 