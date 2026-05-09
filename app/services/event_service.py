"""
Event service for handling event operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.event import Event
from app.schemas.events import EventCreate
from app.infrastructure.logging import get_logger

logger = get_logger()


class EventService:
    """Service for event operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def create_event(self, event_data: EventCreate) -> Event:
        """Create a new event."""
        try:
            event = Event(
                event_type=event_data.event_type,
                entity_type=event_data.entity_type,
                entity_id=event_data.entity_id,
                source=event_data.source,
                event_data=event_data.event_data,
                priority=event_data.priority,
                correlation_id=event_data.correlation_id,
                tenant_id=self.tenant_id,
                processed=False,
                created_at=datetime.utcnow()
            )
            
            self.db.add(event)
            await self.db.flush()
            
            self.logger.info(
                "Event created",
                event_id=event.id,
                event_type=event.event_type,
                entity_id=event.entity_id
            )
            
            return event
            
        except Exception as e:
            self.logger.error("Failed to create event", error=str(e))
            raise
    
    async def get_event(self, event_id: str) -> Optional[Event]:
        """Get event by ID."""
        try:
            stmt = select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            event = result.scalar_one_or_none()
            
            return event
            
        except Exception as e:
            self.logger.error("Failed to get event", event_id=event_id, error=str(e))
            raise
    
    async def list_events(
        self,
        event_type: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        processed: Optional[bool] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> Tuple[List[Event], int]:
        """List events with filtering."""
        try:
            # Build query conditions
            conditions = [Event.tenant_id == self.tenant_id]
            
            if event_type:
                conditions.append(Event.event_type == event_type)
            
            if entity_type:
                conditions.append(Event.entity_type == entity_type)
            
            if entity_id:
                conditions.append(Event.entity_id == entity_id)
            
            if processed is not None:
                conditions.append(Event.processed == processed)
            
            if from_date:
                conditions.append(Event.created_at >= from_date)
            
            if to_date:
                conditions.append(Event.created_at <= to_date)
            
            # Get total count
            count_stmt = select(func.count(Event.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get events
            stmt = (
                select(Event)
                .where(and_(*conditions))
                .order_by(desc(Event.created_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            events = result.scalars().all()
            
            return list(events), total_count
            
        except Exception as e:
            self.logger.error("Failed to list events", error=str(e))
            raise
    
    async def mark_event_processed(self, event_id: str) -> Optional[Event]:
        """Mark event as processed."""
        try:
            stmt = select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            event = result.scalar_one_or_none()
            
            if event:
                event.processed = True
                event.processed_at = datetime.utcnow()
                event.updated_at = datetime.utcnow()
                
                await self.db.flush()
                
                self.logger.info("Event marked as processed", event_id=event_id)
            
            return event
            
        except Exception as e:
            self.logger.error("Failed to mark event processed", event_id=event_id, error=str(e))
            raise
    
    async def delete_event(self, event_id: str) -> bool:
        """Delete event."""
        try:
            stmt = select(Event).where(
                and_(
                    Event.id == event_id,
                    Event.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            event = result.scalar_one_or_none()
            
            if event:
                await self.db.delete(event)
                await self.db.flush()
                
                self.logger.info("Event deleted", event_id=event_id)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to delete event", event_id=event_id, error=str(e))
            raise
    
    async def get_event_stats(
        self,
        from_date: datetime,
        to_date: datetime
    ) -> Dict[str, Any]:
        """Get event statistics."""
        try:
            conditions = [
                Event.tenant_id == self.tenant_id,
                Event.created_at >= from_date,
                Event.created_at <= to_date
            ]
            
            # Total events
            total_stmt = select(func.count(Event.id)).where(and_(*conditions))
            total_result = await self.db.execute(total_stmt)
            total_events = total_result.scalar()
            
            # Processed events
            processed_conditions = conditions + [Event.processed == True]
            processed_stmt = select(func.count(Event.id)).where(and_(*processed_conditions))
            processed_result = await self.db.execute(processed_stmt)
            processed_events = processed_result.scalar()
            
            # Event types
            event_types_stmt = (
                select(Event.event_type, func.count(Event.id))
                .where(and_(*conditions))
                .group_by(Event.event_type)
            )
            event_types_result = await self.db.execute(event_types_stmt)
            event_types = dict(event_types_result.all())
            
            # Entity types
            entity_types_stmt = (
                select(Event.entity_type, func.count(Event.id))
                .where(and_(*conditions))
                .group_by(Event.entity_type)
            )
            entity_types_result = await self.db.execute(entity_types_stmt)
            entity_types = dict(entity_types_result.all())
            
            return {
                "total_events": total_events,
                "processed_events": processed_events,
                "unprocessed_events": total_events - processed_events,
                "event_types": event_types,
                "entity_types": entity_types
            }
            
        except Exception as e:
            self.logger.error("Failed to get event stats", error=str(e))
            raise
    
    async def get_unprocessed_events(
        self,
        limit: int = 50,
        event_type: Optional[str] = None
    ) -> List[Event]:
        """Get unprocessed events for processing."""
        try:
            conditions = [
                Event.tenant_id == self.tenant_id,
                Event.processed == False
            ]
            
            if event_type:
                conditions.append(Event.event_type == event_type)
            
            stmt = (
                select(Event)
                .where(and_(*conditions))
                .order_by(Event.created_at)
                .limit(limit)
            )
            
            result = await self.db.execute(stmt)
            events = result.scalars().all()
            
            return list(events)
            
        except Exception as e:
            self.logger.error("Failed to get unprocessed events", error=str(e))
            raise
