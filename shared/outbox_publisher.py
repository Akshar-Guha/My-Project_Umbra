"""
Outbox Publisher for reliable event publishing.
Implements the outbox pattern for guaranteed event delivery.
"""
import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from shared.event_broker import EventBroker

logger = logging.getLogger(__name__)

Base = declarative_base()


class OutboxEvent(Base):
    """Database model for outbox events."""
    __tablename__ = "outbox_events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_name = Column(String(255), nullable=False)
    payload = Column(Text, nullable=False)  # JSON string
    exchange_name = Column(String(255), nullable=True)
    routing_key = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    processed = Column(Boolean, default=False)
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


class OutboxPublisher:
    """
    Outbox Publisher that stores events in a database table and publishes them
    to the event broker in a separate background process.
    """
    
    def __init__(self, database_url: str, event_broker: EventBroker):
        self.database_url = database_url
        self.event_broker = event_broker
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # Create outbox table if it doesn't exist
        Base.metadata.create_all(bind=self.engine)
        
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
    async def enqueue_event(
        self,
        event_name: str,
        payload: Dict[str, Any],
        exchange_name: str = "umbra_events",
        routing_key: Optional[str] = None
    ) -> int:
        """
        Enqueue an event in the outbox for later publishing.
        
        Args:
            event_name: The name of the event
            payload: Event payload data
            exchange_name: RabbitMQ exchange name
            routing_key: Optional routing key (defaults to event_name)
            
        Returns:
            The outbox event ID
        """
        if routing_key is None:
            routing_key = event_name
            
        db = self.SessionLocal()
        try:
            outbox_event = OutboxEvent(
                event_name=event_name,
                payload=json.dumps(payload),
                exchange_name=exchange_name,
                routing_key=routing_key
            )
            
            db.add(outbox_event)
            db.commit()
            db.refresh(outbox_event)
            
            logger.debug(f"Enqueued event {event_name} in outbox with ID {outbox_event.id}")
            return outbox_event.id
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to enqueue event {event_name}: {e}")
            raise
        finally:
            db.close()
    
    async def start_publisher(self, poll_interval: float = 5.0, max_retries: int = 3):
        """
        Start the background publisher process.
        
        Args:
            poll_interval: How often to check for unpublished events (seconds)
            max_retries: Maximum number of retry attempts per event
        """
        if self._running:
            logger.warning("Outbox publisher is already running")
            return
            
        self._running = True
        self._task = asyncio.create_task(self._publisher_loop(poll_interval, max_retries))
        logger.info("Outbox publisher started")
        
    async def stop_publisher(self):
        """Stop the background publisher process."""
        if not self._running:
            return
            
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
                
        logger.info("Outbox publisher stopped")
        
    async def _publisher_loop(self, poll_interval: float, max_retries: int):
        """Background loop that publishes events from the outbox."""
        while self._running:
            try:
                await self._publish_pending_events(max_retries)
                await asyncio.sleep(poll_interval)
            except Exception as e:
                logger.error(f"Error in outbox publisher loop: {e}")
                await asyncio.sleep(poll_interval)  # Continue running even if there's an error
                
    async def _publish_pending_events(self, max_retries: int):
        """Publish all pending events from the outbox."""
        db = self.SessionLocal()
        try:
            # Get all unpublished events
            pending_events = db.query(OutboxEvent).filter(
                OutboxEvent.processed == False,
                OutboxEvent.retry_count < max_retries
            ).order_by(OutboxEvent.created_at).all()
            
            for event in pending_events:
                try:
                    # Parse payload
                    payload = json.loads(event.payload)
                    
                    # Publish event
                    if self.event_broker.is_connected():
                        await self.event_broker.publish_event(
                            event_name=event.event_name,
                            payload=payload,
                            exchange_name=event.exchange_name,
                            routing_key=event.routing_key
                        )
                        
                        # Mark as processed
                        event.processed = True
                        event.processed_at = datetime.utcnow()
                        event.error_message = None
                        
                        logger.debug(f"Published outbox event {event.id}: {event.event_name}")
                        
                    else:
                        logger.warning("Event broker not connected, skipping outbox publishing")
                        break  # Skip processing until broker is available
                        
                except Exception as e:
                    # Increment retry count and log error
                    event.retry_count += 1
                    event.error_message = str(e)
                    
                    logger.error(
                        f"Failed to publish outbox event {event.id} (attempt {event.retry_count}): {e}"
                    )
                    
                    # If max retries reached, log critical error but don't remove event
                    if event.retry_count >= max_retries:
                        logger.critical(
                            f"Max retries ({max_retries}) reached for outbox event {event.id}: {event.event_name}"
                        )
            
            db.commit()
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to process outbox events: {e}")
        finally:
            db.close()
    
    async def get_pending_count(self) -> int:
        """Get the number of pending events in the outbox."""
        db = self.SessionLocal()
        try:
            count = db.query(OutboxEvent).filter(
                OutboxEvent.processed == False
            ).count()
            return count
        finally:
            db.close()
    
    async def cleanup_processed_events(self, older_than_days: int = 7):
        """
        Clean up processed events older than specified days.
        
        Args:
            older_than_days: Remove processed events older than this many days
        """
        db = self.SessionLocal()
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
            
            deleted_count = db.query(OutboxEvent).filter(
                OutboxEvent.processed == True,
                OutboxEvent.processed_at < cutoff_date
            ).delete()
            
            db.commit()
            
            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} processed outbox events")
                
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to cleanup outbox events: {e}")
        finally:
            db.close()


# Global instance (can be initialized by services that need it)
_outbox_publisher: Optional[OutboxPublisher] = None


def get_outbox_publisher() -> Optional[OutboxPublisher]:
    """Get the global outbox publisher instance."""
    return _outbox_publisher


def initialize_outbox_publisher(database_url: str, event_broker: EventBroker) -> OutboxPublisher:
    """Initialize the global outbox publisher instance."""
    global _outbox_publisher
    _outbox_publisher = OutboxPublisher(database_url, event_broker)
    return _outbox_publisher
