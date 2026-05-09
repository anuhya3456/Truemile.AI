"""
Async event bus for event-driven architecture.
"""
import asyncio
import uuid
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Type
from dataclasses import dataclass, field
from enum import Enum
import json

from app.infrastructure.logging import get_logger
from app.infrastructure.redis import EventStream
from app.models import Event, EventType

logger = get_logger()


class EventPriority(Enum):
    """Event priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class EventMessage:
    """Event message wrapper."""
    
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str = ""
    source: str = "system"
    entity_type: str = ""
    entity_id: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    tenant_id: str = ""
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    priority: EventPriority = EventPriority.NORMAL
    timestamp: datetime = field(default_factory=datetime.utcnow)
    version: str = "1.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "source": self.source,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "data": self.data,
            "tenant_id": self.tenant_id,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "priority": self.priority.value,
            "timestamp": self.timestamp.isoformat(),
            "version": self.version,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EventMessage":
        """Create from dictionary."""
        return cls(
            event_id=data["event_id"],
            event_type=data["event_type"],
            source=data["source"],
            entity_type=data["entity_type"],
            entity_id=data["entity_id"],
            data=data["data"],
            tenant_id=data["tenant_id"],
            correlation_id=data.get("correlation_id"),
            causation_id=data.get("causation_id"),
            priority=EventPriority(data["priority"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            version=data["version"],
        )


class EventHandler:
    """Base class for event handlers."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle an event. Return True if successful."""
        raise NotImplementedError("Subclasses must implement handle method")
    
    def can_handle(self, event_type: str) -> bool:
        """Check if handler can handle this event type."""
        return False


class EventBus:
    """Async event bus for publishing and consuming events."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.handlers: Dict[str, List[EventHandler]] = {}
        self.event_stream = EventStream(tenant_id)
        self.logger = logger.bind(tenant_id=tenant_id)
        self._running = False
        self._consumer_task: Optional[asyncio.Task] = None
    
    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Subscribe a handler to an event type."""
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
        self.logger.info(
            "Handler subscribed",
            event_type=event_type,
            handler_type=type(handler).__name__,
        )
    
    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """Unsubscribe a handler from an event type."""
        if event_type in self.handlers:
            try:
                self.handlers[event_type].remove(handler)
                self.logger.info(
                    "Handler unsubscribed",
                    event_type=event_type,
                    handler_type=type(handler).__name__,
                )
            except ValueError:
                pass
    
    async def publish(self, event: EventMessage) -> bool:
        """Publish an event to the event stream."""
        try:
            # Add tenant_id if not present
            if not event.tenant_id:
                event.tenant_id = self.tenant_id
            
            # Log event publishing
            self.logger.info(
                "Publishing event",
                event_id=event.event_id,
                event_type=event.event_type,
                entity_type=event.entity_type,
                entity_id=event.entity_id,
                priority=event.priority.value,
            )
            
            # Publish to Redis stream
            success = await self.event_stream.publish(event.event_type, event.to_dict())
            
            if success:
                # Store in database for audit trail
                await self._store_event_in_db(event)
            
            return success
            
        except Exception as e:
            self.logger.error(
                "Failed to publish event",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _store_event_in_db(self, event: EventMessage) -> None:
        """Store event in database for audit trail."""
        try:
            from app.infrastructure.database import AsyncSessionFactory
            
            async with AsyncSessionFactory() as session:
                db_event = Event(
                    event_id=event.event_id,
                    event_type=EventType(event.event_type),
                    source=event.source,
                    entity_type=event.entity_type,
                    entity_id=event.entity_id,
                    event_data=event.data,
                    tenant_id=event.tenant_id,
                    correlation_id=event.correlation_id,
                    causation_id=event.causation_id,
                    version=event.version,
                    processed_at=datetime.utcnow(),
                    processing_status="completed",
                )
                
                session.add(db_event)
                await session.commit()
                
        except Exception as e:
            self.logger.error(
                "Failed to store event in database",
                event_id=event.event_id,
                error=str(e),
            )
    
    async def start_consumer(self) -> None:
        """Start the event consumer."""
        if self._running:
            return
        
        self._running = True
        self._consumer_task = asyncio.create_task(self._consume_events())
        self.logger.info("Event consumer started")
    
    async def stop_consumer(self) -> None:
        """Stop the event consumer."""
        self._running = False
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass
        self.logger.info("Event consumer stopped")
    
    async def _consume_events(self) -> None:
        """Consume events from the stream."""
        last_id = "$"
        
        while self._running:
            try:
                # Read events from stream
                events = await self.event_stream.consume(last_id, count=10)
                
                if not events:
                    await asyncio.sleep(1)
                    continue
                
                for stream_name, stream_events in events:
                    for event_id, event_data in stream_events:
                        try:
                            # Parse event
                            event = EventMessage.from_dict(event_data)
                            last_id = event_id
                            
                            # Process event
                            await self._process_event(event)
                            
                        except Exception as e:
                            self.logger.error(
                                "Failed to process event",
                                event_id=event_id,
                                error=str(e),
                            )
                
            except Exception as e:
                self.logger.error("Event consumer error", error=str(e))
                await asyncio.sleep(5)
    
    async def _process_event(self, event: EventMessage) -> None:
        """Process a single event."""
        self.logger.info(
            "Processing event",
            event_id=event.event_id,
            event_type=event.event_type,
        )
        
        # Get handlers for this event type
        handlers = self.handlers.get(event.event_type, [])
        
        if not handlers:
            self.logger.debug(
                "No handlers for event type",
                event_type=event.event_type,
            )
            return
        
        # Execute handlers concurrently
        tasks = []
        for handler in handlers:
            if handler.can_handle(event.event_type):
                task = asyncio.create_task(self._handle_event_safely(handler, event))
                tasks.append(task)
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _handle_event_safely(self, handler: EventHandler, event: EventMessage) -> None:
        """Handle event with error isolation."""
        try:
            success = await handler.handle(event)
            if success:
                self.logger.debug(
                    "Event handled successfully",
                    event_id=event.event_id,
                    handler_type=type(handler).__name__,
                )
            else:
                self.logger.warning(
                    "Event handler returned failure",
                    event_id=event.event_id,
                    handler_type=type(handler).__name__,
                )
        except Exception as e:
            self.logger.error(
                "Event handler error",
                event_id=event.event_id,
                handler_type=type(handler).__name__,
                error=str(e),
            )


# Global event bus registry
_event_buses: Dict[str, EventBus] = {}


def get_event_bus(tenant_id: str) -> EventBus:
    """Get or create an event bus for a tenant."""
    if tenant_id not in _event_buses:
        _event_buses[tenant_id] = EventBus(tenant_id)
    return _event_buses[tenant_id]


async def publish_event(
    event_type: str,
    entity_type: str,
    entity_id: str,
    data: Dict[str, Any],
    tenant_id: str,
    source: str = "system",
    priority: EventPriority = EventPriority.NORMAL,
    correlation_id: Optional[str] = None,
    causation_id: Optional[str] = None,
) -> bool:
    """Publish an event using the global event bus."""
    event = EventMessage(
        event_type=event_type,
        source=source,
        entity_type=entity_type,
        entity_id=entity_id,
        data=data,
        tenant_id=tenant_id,
        priority=priority,
        correlation_id=correlation_id,
        causation_id=causation_id,
    )
    
    event_bus = get_event_bus(tenant_id)
    return await event_bus.publish(event)
