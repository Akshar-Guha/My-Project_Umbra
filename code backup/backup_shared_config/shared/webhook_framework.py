"""
Shared Webhook Framework for Umbra Educational Platform
Provides standardized webhook implementation across all microservices
"""

import asyncio
import json
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Union
from uuid import uuid4

import aiohttp
import pydantic
from pydantic import BaseModel, Field


logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """Standard event types across the platform"""

    # User Events
    USER_REGISTERED = "user.registered"
    USER_LOGIN = "user.login"
    USER_LOGOUT = "user.logout"
    USER_PROFILE_UPDATED = "user.profile.updated"
    USER_PROGRESS_UPDATED = "user.progress.updated"
    USER_ACHIEVEMENT_UNLOCKED = "user.achievement.unlocked"

    # Course Events
    COURSE_ENROLLED = "course.enrolled"
    COURSE_COMPLETED = "course.completed"
    COURSE_PROGRESS_UPDATED = "course.progress.updated"
    COURSE_CONTENT_UPDATED = "course.content.updated"

    # Assessment Events
    ASSESSMENT_STARTED = "assessment.started"
    ASSESSMENT_SUBMITTED = "assessment.submitted"
    ASSESSMENT_GRADED = "assessment.graded"
    ASSESSMENT_FAILED = "assessment.failed"
    ASSESSMENT_PASSED = "assessment.passed"

    # Recommendation Events
    RECOMMENDATIONS_GENERATED = "recommendations.generated"
    RECOMMENDATION_CLICKED = "recommendation.clicked"
    RECOMMENDATION_DISMISSED = "recommendation.dismissed"

    # Content Events
    CONTENT_CREATED = "content.created"
    CONTENT_UPDATED = "content.updated"
    CONTENT_DELETED = "content.deleted"
    CONTENT_VIEWED = "content.viewed"

    # Analytics Events
    ANALYTICS_REPORT_GENERATED = "analytics.report.generated"
    ANALYTICS_INSIGHT_DISCOVERED = "analytics.insight.discovered"
    ANALYTICS_ALERT_TRIGGERED = "analytics.alert.triggered"

    # Notification Events
    NOTIFICATION_SENT = "notification.sent"
    NOTIFICATION_DELIVERED = "notification.delivered"
    NOTIFICATION_FAILED = "notification.failed"

    # System Events
    SERVICE_HEALTH_CHECK = "system.health.check"
    SERVICE_ERROR = "system.error"
    SERVICE_STARTUP = "system.startup"
    SERVICE_SHUTDOWN = "system.shutdown"


class WebhookEvent(BaseModel):
    """Standard webhook event structure"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: EventType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source_service: str
    version: str = "1.0"
    data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None
    correlation_id: Optional[str] = None
    user_id: Optional[str] = None

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class WebhookDeliveryStatus(str, Enum):
    """Webhook delivery status tracking"""

    PENDING = "pending"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETRYING = "retrying"
    ABANDONED = "abandoned"


@dataclass
class WebhookEndpoint:
    """Webhook endpoint configuration"""

    url: str
    secret: Optional[str] = None
    events: List[EventType] = None
    active: bool = True
    max_retries: int = 3
    timeout: int = 30
    headers: Optional[Dict[str, str]] = None


class WebhookDeliveryRecord(BaseModel):
    """Track webhook delivery attempts"""

    webhook_id: str
    endpoint_url: str
    event_type: EventType
    status: WebhookDeliveryStatus
    attempts: int = 0
    last_attempt: Optional[datetime] = None
    next_retry: Optional[datetime] = None
    response_code: Optional[int] = None
    response_body: Optional[str] = None
    error_message: Optional[str] = None


class WebhookHandler(ABC):
    """Abstract base class for webhook handlers"""

    @abstractmethod
    async def handle(self, event: WebhookEvent) -> bool:
        """Handle incoming webhook event. Return True if successful."""
        pass

    @abstractmethod
    def get_supported_events(self) -> List[EventType]:
        """Return list of event types this handler supports"""
        pass


class WebhookRegistry:
    """Registry for webhook handlers and endpoints"""

    def __init__(self):
        self._handlers: Dict[EventType, List[WebhookHandler]] = {}
        self._endpoints: Dict[str, WebhookEndpoint] = {}
        self._delivery_records: List[WebhookDeliveryRecord] = []

    def register_handler(self, handler: WebhookHandler):
        """Register a webhook handler for specific event types"""
        for event_type in handler.get_supported_events():
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)
            logger.info(
                f"Registered handler {handler.__class__.__name__} for event {event_type}"
            )

    def register_endpoint(self, name: str, endpoint: WebhookEndpoint):
        """Register a webhook endpoint"""
        self._endpoints[name] = endpoint
        logger.info(f"Registered webhook endpoint: {name} -> {endpoint.url}")

    def get_handlers(self, event_type: EventType) -> List[WebhookHandler]:
        """Get all handlers for a specific event type"""
        return self._handlers.get(event_type, [])

    def get_endpoints_for_event(self, event_type: EventType) -> List[WebhookEndpoint]:
        """Get all endpoints that should receive this event type"""
        return [
            endpoint
            for endpoint in self._endpoints.values()
            if endpoint.active
            and (not endpoint.events or event_type in endpoint.events)
        ]


class WebhookPublisher:
    """Publishes webhook events to registered endpoints"""

    def __init__(self, registry: WebhookRegistry):
        self.registry = registry
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def publish_event(self, event: WebhookEvent) -> List[WebhookDeliveryRecord]:
        """Publish event to all registered endpoints and handlers"""
        delivery_records = []

        # Process internal handlers
        await self._process_internal_handlers(event)

        # Send to external webhook endpoints
        endpoints = self.registry.get_endpoints_for_event(event.event_type)

        if not endpoints:
            logger.debug(f"No endpoints registered for event type: {event.event_type}")
            return delivery_records

        # Send webhooks concurrently
        tasks = [self._send_webhook(endpoint, event) for endpoint in endpoints]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for endpoint, result in zip(endpoints, results):
            if isinstance(result, Exception):
                record = WebhookDeliveryRecord(
                    webhook_id=event.id,
                    endpoint_url=endpoint.url,
                    event_type=event.event_type,
                    status=WebhookDeliveryStatus.FAILED,
                    attempts=1,
                    last_attempt=datetime.utcnow(),
                    error_message=str(result),
                )
            else:
                record = result

            delivery_records.append(record)
            self.registry._delivery_records.append(record)

        return delivery_records

    async def _process_internal_handlers(self, event: WebhookEvent):
        """Process internal webhook handlers"""
        handlers = self.registry.get_handlers(event.event_type)

        if not handlers:
            return

        tasks = [handler.handle(event) for handler in handlers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for handler, result in zip(handlers, results):
            if isinstance(result, Exception):
                logger.error(f"Handler {handler.__class__.__name__} failed: {result}")
            elif result:
                logger.debug(
                    f"Handler {handler.__class__.__name__} processed event successfully"
                )
            else:
                logger.warning(f"Handler {handler.__class__.__name__} returned False")

    async def _send_webhook(
        self, endpoint: WebhookEndpoint, event: WebhookEvent
    ) -> WebhookDeliveryRecord:
        """Send webhook to a specific endpoint"""
        record = WebhookDeliveryRecord(
            webhook_id=event.id,
            endpoint_url=endpoint.url,
            event_type=event.event_type,
            status=WebhookDeliveryStatus.PENDING,
            attempts=0,
        )

        payload = event.json()
        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Event": event.event_type.value,
            "X-Webhook-ID": event.id,
            "X-Webhook-Timestamp": event.timestamp.isoformat(),
            **(endpoint.headers or {}),
        }

        # Add signature if secret is provided
        if endpoint.secret:
            import hmac
            import hashlib

            signature = hmac.new(
                endpoint.secret.encode(), payload.encode(), hashlib.sha256
            ).hexdigest()
            headers["X-Webhook-Signature"] = f"sha256={signature}"

        for attempt in range(endpoint.max_retries + 1):
            record.attempts = attempt + 1
            record.last_attempt = datetime.utcnow()
            record.status = (
                WebhookDeliveryStatus.RETRYING
                if attempt > 0
                else WebhookDeliveryStatus.PENDING
            )

            try:
                timeout = aiohttp.ClientTimeout(total=endpoint.timeout)
                async with self.session.post(
                    endpoint.url, data=payload, headers=headers, timeout=timeout
                ) as response:
                    record.response_code = response.status
                    record.response_body = await response.text()

                    if 200 <= response.status < 300:
                        record.status = WebhookDeliveryStatus.DELIVERED
                        logger.info(f"Webhook delivered successfully to {endpoint.url}")
                        return record
                    else:
                        logger.warning(
                            f"Webhook failed with status {response.status}: {endpoint.url}"
                        )

            except Exception as e:
                record.error_message = str(e)
                logger.error(f"Webhook delivery attempt {attempt + 1} failed: {e}")

            # Wait before retry (exponential backoff)
            if attempt < endpoint.max_retries:
                wait_time = 2**attempt
                await asyncio.sleep(wait_time)

        record.status = WebhookDeliveryStatus.ABANDONED
        logger.error(
            f"Webhook delivery abandoned after {endpoint.max_retries + 1} attempts: {endpoint.url}"
        )
        return record


class WebhookEventBuilder:
    """Builder pattern for creating webhook events"""

    def __init__(self, source_service: str):
        self.source_service = source_service
        self._event_type: Optional[EventType] = None
        self._data: Dict[str, Any] = {}
        self._metadata: Dict[str, Any] = {}
        self._user_id: Optional[str] = None
        self._correlation_id: Optional[str] = None

    def event_type(self, event_type: EventType) -> "WebhookEventBuilder":
        self._event_type = event_type
        return self

    def data(self, **kwargs) -> "WebhookEventBuilder":
        self._data.update(kwargs)
        return self

    def metadata(self, **kwargs) -> "WebhookEventBuilder":
        self._metadata.update(kwargs)
        return self

    def user_id(self, user_id: str) -> "WebhookEventBuilder":
        self._user_id = user_id
        return self

    def correlation_id(self, correlation_id: str) -> "WebhookEventBuilder":
        self._correlation_id = correlation_id
        return self

    def build(self) -> WebhookEvent:
        if not self._event_type:
            raise ValueError("Event type is required")

        return WebhookEvent(
            event_type=self._event_type,
            source_service=self.source_service,
            data=self._data,
            metadata=self._metadata or None,
            user_id=self._user_id,
            correlation_id=self._correlation_id,
        )


# Global webhook registry instance
webhook_registry = WebhookRegistry()


def create_event_builder(source_service: str) -> WebhookEventBuilder:
    """Create a new event builder for the specified service"""
    return WebhookEventBuilder(source_service)


async def publish_event(event: WebhookEvent) -> List[WebhookDeliveryRecord]:
    """Convenience function to publish an event"""
    async with WebhookPublisher(webhook_registry) as publisher:
        return await publisher.publish_event(event)


# Decorator for automatic event publishing
def webhook_trigger(event_type: EventType, extract_data: Callable = None):
    """Decorator to automatically publish webhook events when a function is called"""

    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)

            # Extract data for the webhook
            if extract_data:
                data = extract_data(result, *args, **kwargs)
            else:
                data = {"result": result}

            # Create and publish event
            event = (
                create_event_builder(func.__module__)
                .event_type(event_type)
                .data(**data)
                .build()
            )
            await publish_event(event)

            return result

        def sync_wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            # Extract data for the webhook
            if extract_data:
                data = extract_data(result, *args, **kwargs)
            else:
                data = {"result": result}

            # Create and publish event
            event = (
                create_event_builder(func.__module__)
                .event_type(event_type)
                .data(**data)
                .build()
            )
            asyncio.create_task(publish_event(event))

            return result

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator
