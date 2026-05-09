"""
Events API routes.
"""
from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.events import EventCreate, EventResponse, EventListResponse, EventStatsResponse
from app.services.event_service import EventService
from app.events.event_bus import EventBus
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


@router.post("/", response_model=EventResponse)
async def create_event(
    event: EventCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new event."""
    try:
        event_service = EventService(db, tenant_id)
        
        # Create event in database
        created_event = await event_service.create_event(event)
        
        # Publish to event bus
        event_bus = EventBus()
        await event_bus.publish(
            event_type=event.event_type,
            data=event.event_data,
            entity_type=event.entity_type,
            entity_id=event.entity_id,
            source=event.source,
            tenant_id=tenant_id
        )
        
        logger.info(
            "Event created and published",
            event_id=created_event.id,
            event_type=event.event_type,
            entity_id=event.entity_id
        )
        
        return EventResponse.from_orm(created_event)
        
    except Exception as e:
        logger.error("Failed to create event", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create event")


@router.get("/", response_model=EventListResponse)
async def list_events(
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    entity_id: Optional[str] = Query(None, description="Filter by entity ID"),
    processed: Optional[bool] = Query(None, description="Filter by processed status"),
    from_date: Optional[datetime] = Query(None, description="Filter events from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter events to this date"),
    limit: int = Query(100, ge=1, le=1000, description="Number of events to return"),
    offset: int = Query(0, ge=0, description="Number of events to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List events with filtering."""
    try:
        event_service = EventService(db, tenant_id)
        
        events, total_count = await event_service.list_events(
            event_type=event_type,
            entity_type=entity_type,
            entity_id=entity_id,
            processed=processed,
            from_date=from_date,
            to_date=to_date,
            limit=limit,
            offset=offset
        )
        
        return EventListResponse(
            events=[EventResponse.from_orm(event) for event in events],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list events", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list events")


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get event by ID."""
    try:
        event_service = EventService(db, tenant_id)
        event = await event_service.get_event(event_id)
        
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        return EventResponse.from_orm(event)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get event", event_id=event_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get event")


@router.post("/{event_id}/mark-processed")
async def mark_event_processed(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Mark event as processed."""
    try:
        event_service = EventService(db, tenant_id)
        event = await event_service.mark_event_processed(event_id)
        
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        logger.info("Event marked as processed", event_id=event_id)
        
        return {"message": "Event marked as processed"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to mark event processed", event_id=event_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to mark event as processed")


@router.delete("/{event_id}")
async def delete_event(
    event_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Delete event."""
    try:
        event_service = EventService(db, tenant_id)
        success = await event_service.delete_event(event_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Event not found")
        
        logger.info("Event deleted", event_id=event_id)
        
        return {"message": "Event deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete event", event_id=event_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete event")


@router.get("/stats/summary", response_model=EventStatsResponse)
async def get_event_stats(
    from_date: Optional[datetime] = Query(None, description="Stats from this date"),
    to_date: Optional[datetime] = Query(None, description="Stats to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get event statistics."""
    try:
        event_service = EventService(db, tenant_id)
        
        # Default to last 24 hours if no dates provided
        if not from_date:
            from_date = datetime.utcnow() - timedelta(hours=24)
        if not to_date:
            to_date = datetime.utcnow()
        
        stats = await event_service.get_event_stats(from_date, to_date)
        
        return EventStatsResponse(
            total_events=stats["total_events"],
            processed_events=stats["processed_events"],
            unprocessed_events=stats["unprocessed_events"],
            event_types=stats["event_types"],
            entity_types=stats["entity_types"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get event stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get event statistics")
