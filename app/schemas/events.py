"""
Event-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    """Schema for creating events."""
    event_type: str = Field(..., description="Type of event")
    entity_type: str = Field(..., description="Type of entity")
    entity_id: str = Field(..., description="ID of entity")
    source: str = Field(..., description="Event source")
    event_data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
    priority: str = Field(default="normal", description="Event priority")
    correlation_id: Optional[str] = Field(None, description="Correlation ID for tracking")


class EventResponse(BaseModel):
    """Schema for event response."""
    id: str
    event_type: str
    entity_type: str
    entity_id: str
    source: str
    event_data: Dict[str, Any]
    priority: str
    correlation_id: Optional[str]
    processed: bool
    processed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EventListResponse(BaseModel):
    """Schema for event list response."""
    events: List[EventResponse]
    total_count: int
    limit: int
    offset: int


class EventStatsResponse(BaseModel):
    """Schema for event statistics response."""
    total_events: int
    processed_events: int
    unprocessed_events: int
    event_types: Dict[str, int]
    entity_types: Dict[str, int]
    from_date: Optional[datetime]
    to_date: Optional[datetime]
