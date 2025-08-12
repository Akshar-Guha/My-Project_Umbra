from pydantic import BaseModel, Field, validator, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from src.core.enums import (
    Environment, 
    NotificationType
)

class NotificationBase(BaseModel):
    """Base notification model for shared attributes"""
    user_id: UUID
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    
    # Enum-based notification type and environment
    notification_type: NotificationType = NotificationType.IN_APP
    environment: Environment = Environment.DEVELOPMENT
    
    # Optional delivery metadata
    recipient_email: Optional[EmailStr] = None
    recipient_phone: Optional[str] = None

class NotificationCreate(NotificationBase):
    """Schema for notification creation"""
    @validator('title')
    def validate_title(cls, title):
        """Basic title validation"""
        if len(title) < 1:
            raise ValueError("Notification title must not be empty")
        return title

class NotificationResponse(NotificationBase):
    """Schema for notification response"""
    id: UUID
    is_read: bool = False
    is_sent: bool = False
    
    created_at: datetime
    sent_at: Optional[datetime]
    read_at: Optional[datetime]
    
    metadata: Optional[Dict[str, Any]] = {}

    class Config:
        orm_mode = True

class NotificationTemplateBase(BaseModel):
    """Base notification template model"""
    name: str = Field(..., min_length=2, max_length=200)
    subject: Optional[str] = Field(None, max_length=200)
    body_template: str = Field(..., min_length=1, max_length=2000)
    
    # Enum-based template type and environment
    template_type: NotificationType = NotificationType.IN_APP
    environment: Environment = Environment.DEVELOPMENT

class NotificationTemplateCreate(NotificationTemplateBase):
    """Schema for notification template creation"""
    pass

class NotificationTemplateResponse(NotificationTemplateBase):
    """Schema for notification template response"""
    id: UUID
    is_active: bool = True
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True

class UserNotificationPreferenceBase(BaseModel):
    """Base user notification preference model"""
    user_id: UUID
    
    # Notification type preferences using enum
    enabled_notification_types: List[NotificationType] = [
        NotificationType.IN_APP
    ]
    
    # Communication channel preferences
    email_notifications_enabled: bool = True
    sms_notifications_enabled: bool = False
    push_notifications_enabled: bool = True

class UserNotificationPreferenceCreate(UserNotificationPreferenceBase):
    """Schema for user notification preference creation"""
    pass

class UserNotificationPreferenceResponse(UserNotificationPreferenceBase):
    """Schema for user notification preference response"""
    id: UUID
    is_active: bool = True
    last_updated: Optional[datetime]

    class Config:
        orm_mode = True

class NotificationUpdate(BaseModel):
    """Schema for notification update"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    message: Optional[str] = Field(None, min_length=1, max_length=1000)
    notification_type: Optional[NotificationType] = None
    environment: Optional[Environment] = None
    is_read: Optional[bool] = None
    is_sent: Optional[bool] = None

class NotificationBulkResponse(BaseModel):
    """Schema for bulk notification retrieval"""
    notifications: List[NotificationResponse]
    total_count: int
    page: int
    page_size: int 