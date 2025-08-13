import asyncio
import json
import logging
from typing import Optional

import aio_pika
from aio_pika import Message
from aio_pika.abc import AbstractRobustConnection, ExchangeType

# Mock RABBITMQ_URL for now
RABBITMQ_URL = "amqp://guest:guest@rabbitmq:5672/"

logger = logging.getLogger(__name__)


class EventBroker:
    """
    Manages the connection to RabbitMQ and provides methods for publishing events.
    """

    def __init__(self, amqp_url: str):
        self.amqp_url = amqp_url
        self._connection: Optional[AbstractRobustConnection] = None
        self._channel: Optional[aio_pika.Channel] = None
        self._connection_lock = asyncio.Lock()

    async def connect(self) -> None:
        """
        Establishes a robust connection and channel to the RabbitMQ server.
        If the connection already exists, this method does nothing.
        """
        async with self._connection_lock:
            if self.is_connected():
                logger.info("Event broker connection already established.")
                return

            try:
                logger.info("Attempting to connect to RabbitMQ...")
                self._connection = await aio_pika.connect_robust(self.amqp_url)
                self._channel = await self._connection.channel()
                # RobustConnection handles reconnection internally; explicit close callbacks are not required
                logger.info("Successfully configured RabbitMQ event broker.")
            except Exception as e:
                logger.error(f"Failed to connect to RabbitMQ: {e}", exc_info=True)
                self._connection = None
                self._channel = None
                raise

    def _on_connection_closed(self, sender, exc):
        logger.warning(f"RabbitMQ connection closed. Exception: {exc}")
        # The robust connection will handle reconnection automatically.

    def is_connected(self) -> bool:
        """Checks if the connection to RabbitMQ is active."""
        return self._connection is not None and not self._connection.is_closed

    async def close(self) -> None:
        """Closes the channel and connection to RabbitMQ."""
        if self._channel and not self._channel.is_closed:
            await self._channel.close()
            logger.info("RabbitMQ channel closed.")
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            logger.info("RabbitMQ connection closed.")
        self._connection = None
        self._channel = None

    async def publish_event(
        self,
        event_name: str,
        payload: dict,
        exchange_name: str = "umbra_events",
        exchange_type: ExchangeType = ExchangeType.TOPIC,
    ) -> None:
        """
        Declares an exchange and publishes an event.

        Args:
            event_name (str): The routing key for the event (e.g., "user.created").
            payload (dict): The JSON serializable payload for the event.
            exchange_name (str): The name of the exchange to publish to.
            exchange_type (ExchangeType): The type of the exchange.
        """
        if not self.is_connected() or self._channel is None:
            logger.error("Cannot publish event: Event broker is not connected.")
            raise ConnectionError("Event broker is not connected.")

        try:
            exchange = await self._channel.declare_exchange(
                exchange_name, exchange_type, durable=True
            )

            message_body = json.dumps(payload, indent=4).encode("utf-8")
            message = Message(
                body=message_body,
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )

            await exchange.publish(message, routing_key=event_name)
            logger.info(
                f"Published event '{event_name}' " f"to exchange '{exchange_name}'."
            )
        except Exception as e:
            logger.error(f"Failed to publish event '{event_name}': {e}", exc_info=True)
            raise


# Create a global instance of the event broker
# This instance will be shared across the application.
event_broker = EventBroker(RABBITMQ_URL)


# FastAPI dependency and startup/shutdown events
async def get_event_broker() -> EventBroker:
    """FastAPI dependency to get the shared event broker instance."""
    if not event_broker.is_connected():
        await event_broker.connect()
    return event_broker


async def connect_to_broker():
    """Event handler for FastAPI startup to connect to the broker."""
    await event_broker.connect()


async def close_broker_connection():
    """Event handler for FastAPI shutdown to close the broker connection."""
    await event_broker.close()
