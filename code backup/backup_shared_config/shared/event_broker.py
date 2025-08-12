"""
Event Broker for Microservices Communication
Handles RabbitMQ integration for event-driven architecture
"""

import asyncio
import json
import logging
from typing import Dict, List, Callable, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import aio_pika
from aio_pika import Message, DeliveryMode, ExchangeType
from aio_pika.abc import (
    AbstractConnection,
    AbstractChannel,
    AbstractExchange,
    AbstractQueue,
)

from .webhook_framework import WebhookEvent, EventType


logger = logging.getLogger(__name__)


@dataclass
class EventSubscription:
    """Event subscription configuration"""

    event_type: EventType
    handler: Callable[[WebhookEvent], None]
    queue_name: str
    durable: bool = True
    auto_ack: bool = False


class EventBroker:
    """RabbitMQ-based event broker for microservices communication"""

    def __init__(self, rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"):
        self.rabbitmq_url = rabbitmq_url
        self.connection: Optional[AbstractConnection] = None
        self.channel: Optional[AbstractChannel] = None
        self.exchange: Optional[AbstractExchange] = None
        self.subscriptions: Dict[str, EventSubscription] = {}
        self.queues: Dict[str, AbstractQueue] = {}

    async def connect(self):
        """Establish connection to RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
            self.channel = await self.connection.channel()

            # Declare the main events exchange
            self.exchange = await self.channel.declare_exchange(
                "umbra_events", ExchangeType.TOPIC, durable=True
            )

            logger.info("Connected to RabbitMQ successfully")

        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise

    async def disconnect(self):
        """Close RabbitMQ connection"""
        if self.connection:
            await self.connection.close()
            logger.info("Disconnected from RabbitMQ")

    async def publish_event(self, event: WebhookEvent):
        """Publish an event to the message broker"""
        if not self.exchange:
            raise RuntimeError("Not connected to RabbitMQ")

        try:
            # Create routing key from event type
            routing_key = event.event_type.value.replace(".", "_")

            # Prepare message
            message_body = event.json().encode()
            message = Message(
                message_body,
                delivery_mode=DeliveryMode.PERSISTENT,
                headers={
                    "event_id": event.id,
                    "event_type": event.event_type.value,
                    "source_service": event.source_service,
                    "timestamp": event.timestamp.isoformat(),
                    "user_id": event.user_id,
                    "correlation_id": event.correlation_id,
                },
            )

            # Publish to exchange
            await self.exchange.publish(message, routing_key=routing_key)

            logger.info(f"Published event {event.event_type} with ID {event.id}")

        except Exception as e:
            logger.error(f"Failed to publish event {event.id}: {e}")
            raise

    async def subscribe_to_event(self, subscription: EventSubscription):
        """Subscribe to a specific event type"""
        if not self.channel:
            raise RuntimeError("Not connected to RabbitMQ")

        try:
            # Declare queue
            queue = await self.channel.declare_queue(
                subscription.queue_name, durable=subscription.durable
            )

            # Bind queue to exchange with routing key
            routing_key = subscription.event_type.value.replace(".", "_")
            await queue.bind(self.exchange, routing_key=routing_key)

            # Set up consumer
            async def message_handler(message: aio_pika.IncomingMessage):
                async with message.process(ignore_processed=True):
                    try:
                        # Parse event from message
                        event_data = json.loads(message.body.decode())
                        event = WebhookEvent(**event_data)

                        # Call the handler
                        await subscription.handler(event)

                        # Acknowledge message if not auto-ack
                        if not subscription.auto_ack:
                            message.ack()

                        logger.debug(
                            f"Processed event {event.id} in queue {subscription.queue_name}"
                        )

                    except Exception as e:
                        logger.error(
                            f"Error processing message in queue {subscription.queue_name}: {e}"
                        )
                        # Reject message and don't requeue to avoid infinite loops
                        message.reject(requeue=False)

            # Start consuming
            await queue.consume(message_handler)

            # Store subscription and queue references
            self.subscriptions[subscription.queue_name] = subscription
            self.queues[subscription.queue_name] = queue

            logger.info(
                f"Subscribed to {subscription.event_type} on queue {subscription.queue_name}"
            )

        except Exception as e:
            logger.error(f"Failed to subscribe to event {subscription.event_type}: {e}")
            raise

    async def subscribe_to_multiple_events(
        self, subscriptions: List[EventSubscription]
    ):
        """Subscribe to multiple event types"""
        for subscription in subscriptions:
            await self.subscribe_to_event(subscription)

    async def create_dead_letter_queue(self, original_queue_name: str) -> str:
        """Create a dead letter queue for failed messages"""
        dlq_name = f"{original_queue_name}_dlq"

        dlq = await self.channel.declare_queue(
            dlq_name,
            durable=True,
            arguments={
                "x-message-ttl": 86400000,  # 24 hours
                "x-max-length": 1000,  # Max 1000 messages
            },
        )

        logger.info(f"Created dead letter queue: {dlq_name}")
        return dlq_name

    async def setup_retry_mechanism(self, queue_name: str, max_retries: int = 3):
        """Set up retry mechanism for failed messages"""
        retry_exchange_name = f"{queue_name}_retry"

        # Create retry exchange
        retry_exchange = await self.channel.declare_exchange(
            retry_exchange_name, ExchangeType.DIRECT, durable=True
        )

        # Create retry queue with TTL
        retry_queue = await self.channel.declare_queue(
            f"{queue_name}_retry",
            durable=True,
            arguments={
                "x-message-ttl": 30000,  # 30 seconds
                "x-dead-letter-exchange": "umbra_events",
                "x-dead-letter-routing-key": queue_name,
            },
        )

        await retry_queue.bind(retry_exchange, routing_key="retry")

        logger.info(f"Set up retry mechanism for queue: {queue_name}")

    async def get_queue_stats(self, queue_name: str) -> Dict[str, Any]:
        """Get statistics for a specific queue"""
        if queue_name not in self.queues:
            return {}

        queue = self.queues[queue_name]

        # This would typically use RabbitMQ Management API
        # For now, return basic info
        return {
            "name": queue_name,
            "messages": 0,  # Would get from management API
            "consumers": 0,  # Would get from management API
            "status": "active" if queue_name in self.subscriptions else "inactive",
        }


class EventHandler:
    """Base class for event handlers in microservices"""

    def __init__(self, service_name: str, broker: EventBroker):
        self.service_name = service_name
        self.broker = broker
        self.subscriptions: List[EventSubscription] = []

    def subscribe_to(
        self, event_type: EventType, handler_method: str, queue_suffix: str = ""
    ):
        """Decorator to subscribe to events"""

        def decorator(func):
            queue_name = f"{self.service_name}_{event_type.value.replace('.', '_')}"
            if queue_suffix:
                queue_name += f"_{queue_suffix}"

            subscription = EventSubscription(
                event_type=event_type, handler=func, queue_name=queue_name
            )

            self.subscriptions.append(subscription)
            return func

        return decorator

    async def start_listening(self):
        """Start listening to all subscribed events"""
        if not self.broker.connection:
            await self.broker.connect()

        await self.broker.subscribe_to_multiple_events(self.subscriptions)
        logger.info(
            f"Service {self.service_name} started listening to {len(self.subscriptions)} event types"
        )

    async def stop_listening(self):
        """Stop listening to events"""
        await self.broker.disconnect()
        logger.info(f"Service {self.service_name} stopped listening to events")


# Global event broker instance
event_broker = EventBroker()


async def publish_event_to_broker(event: WebhookEvent):
    """Convenience function to publish event to message broker"""
    if not event_broker.connection:
        await event_broker.connect()

    await event_broker.publish_event(event)


# Decorator for automatic event publishing to message broker
def publish_event(event_type: EventType, extract_data: Callable = None):
    """Decorator to automatically publish events to message broker"""

    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)

            # Extract data for the event
            if extract_data:
                data = extract_data(result, *args, **kwargs)
            else:
                data = {"result": str(result)[:1000]}  # Limit size

            # Create event
            from .webhook_framework import create_event_builder

            event = (
                create_event_builder(func.__module__)
                .event_type(event_type)
                .data(**data)
                .build()
            )

            # Publish to broker
            await publish_event_to_broker(event)

            return result

        def sync_wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            # Extract data for the event
            if extract_data:
                data = extract_data(result, *args, **kwargs)
            else:
                data = {"result": str(result)[:1000]}  # Limit size

            # Create event
            from .webhook_framework import create_event_builder

            event = (
                create_event_builder(func.__module__)
                .event_type(event_type)
                .data(**data)
                .build()
            )

            # Publish to broker asynchronously
            asyncio.create_task(publish_event_to_broker(event))

            return result

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator
