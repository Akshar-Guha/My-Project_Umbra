# microservices/notification-service/listener.py

import json
import os
import pika
from shared.logging_config import setup_service_logging

logger = setup_service_logging("notification-service")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")


def on_message_received(ch, method, properties, body):
    """Callback function to process messages from RabbitMQ."""
    try:
        event_data = json.loads(body)
        routing_key = method.routing_key
        logger.info(f"Received event '{routing_key}' with data: {event_data}")

        if routing_key == "user.created":
            email = event_data.get("email")
            logger.info(f"Sending welcome notification to user: {email}")
            # In a real app, you would implement email/push notification logic here

        ch.basic_ack(delivery_tag=method.delivery_tag)
        logger.info("Message acknowledged.")

    except json.JSONDecodeError:
        logger.error("Failed to decode message body.")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        logger.error(f"An unexpected error occurred in on_message_received: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_listening():
    """Connects to RabbitMQ and starts consuming messages."""
    connection = None
    try:
        connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
        channel = connection.channel()

        exchange_name = "user_events"
        channel.exchange_declare(
            exchange=exchange_name, exchange_type="topic", durable=True
        )

        queue_name = "notification_service_queue"
        channel.queue_declare(queue=queue_name, durable=True)

        channel.queue_bind(
            exchange=exchange_name, queue=queue_name, routing_key="user.created"
        )

        channel.basic_consume(queue=queue_name, on_message_callback=on_message_received)

        logger.info(
            "Notification service is waiting for messages. Press CTRL+C to exit."
        )
        channel.start_consuming()

    except pika.exceptions.AMQPConnectionError as e:
        logger.error(f"Failed to connect to RabbitMQ: {e}")
    except KeyboardInterrupt:
        logger.info("Shutting down listener.")
    except Exception as e:
        logger.error(f"An unexpected error occurred in start_listening: {e}")
    finally:
        if connection and connection.is_open:
            connection.close()
            logger.info("RabbitMQ connection closed.")


if __name__ == "__main__":
    start_listening()
