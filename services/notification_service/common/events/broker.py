# microservices/common/events/broker.py

import pika
import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")


def publish_event(exchange_name: str, routing_key: str, body: dict):
    """Publishes an event to a RabbitMQ exchange."""
    try:
        connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
        channel = connection.channel()

        channel.exchange_declare(
            exchange=exchange_name, exchange_type="topic", durable=True
        )

        message = json.dumps(body).encode("utf-8")

        channel.basic_publish(
            exchange=exchange_name,
            routing_key=routing_key,
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=2,  # make message persistent
            ),
        )
        logger.info(f"Published event {routing_key} to exchange {exchange_name}")
        connection.close()
        return True
    except pika.exceptions.AMQPConnectionError as e:
        logger.error(f"Failed to connect to RabbitMQ: {e}")
        return False
    except Exception as e:
        logger.error(f"An unexpected error occurred while publishing event: {e}")
        return False
