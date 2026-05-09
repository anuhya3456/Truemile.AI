"""
Operations-related domain models.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Float, Boolean, Enum, ForeignKey, JSON, Numeric, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import enum

from .base import BaseModel


class LoadStatus(enum.Enum):
    """Load lifecycle status."""
    DRAFT = "draft"
    CONFIRMED = "confirmed"
    ASSIGNED = "assigned"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class LoadPriority(enum.Enum):
    """Load priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"
    CRITICAL = "critical"


class Load(BaseModel):
    """Shipment/load entity."""
    
    __tablename__ = "loads"
    
    fleet_id = Column(UUID(as_uuid=True), ForeignKey("fleets.id"), nullable=False)
    origin_terminal_id = Column(UUID(as_uuid=True), ForeignKey("terminals.id"), nullable=False)
    destination_terminal_id = Column(UUID(as_uuid=True), ForeignKey("terminals.id"), nullable=True)
    
    # Load identification
    load_number = Column(String(50), nullable=False)
    reference_number = Column(String(50), nullable=True)
    broker_load_id = Column(String(50), nullable=True)
    
    # Customer and broker information
    customer_name = Column(String(100), nullable=False)
    broker_name = Column(String(100), nullable=True)
    
    # Location details
    origin_address = Column(String(500), nullable=False)
    origin_city = Column(String(100), nullable=False)
    origin_state = Column(String(50), nullable=False)
    origin_zip = Column(String(20), nullable=False)
    origin_latitude = Column(Float, nullable=False)
    origin_longitude = Column(Float, nullable=False)
    
    destination_address = Column(String(500), nullable=False)
    destination_city = Column(String(100), nullable=False)
    destination_state = Column(String(50), nullable=False)
    destination_zip = Column(String(20), nullable=False)
    destination_latitude = Column(Float, nullable=False)
    destination_longitude = Column(Float, nullable=False)
    
    # Load specifications
    weight = Column(Float, nullable=False)  # pounds
    volume = Column(Float, nullable=True)   # cubic feet
    pieces = Column(Integer, nullable=True)
    commodity_type = Column(String(100), nullable=True)
    hazardous_material = Column(Boolean, default=False, nullable=False)
    temperature_controlled = Column(Boolean, default=False, nullable=False)
    required_equipment = Column(String(100), nullable=True)
    
    # Timing requirements
    status = Column(Enum(LoadStatus), default=LoadStatus.DRAFT, nullable=False)
    priority = Column(Enum(LoadPriority), default=LoadPriority.NORMAL, nullable=False)
    
    pickup_appointment_start = Column(DateTime(timezone=True), nullable=True)
    pickup_appointment_end = Column(DateTime(timezone=True), nullable=True)
    delivery_appointment_start = Column(DateTime(timezone=True), nullable=True)
    delivery_appointment_end = Column(DateTime(timezone=True), nullable=True)
    
    # Financial information
    revenue = Column(Numeric(10, 2), nullable=True)
    rate_per_mile = Column(Numeric(10, 2), nullable=True)
    estimated_miles = Column(Float, nullable=True)
    actual_miles = Column(Float, nullable=True)
    
    # Special requirements
    special_instructions = Column(String(1000), nullable=True)
    delivery_requirements = Column(String(500), nullable=True)
    
    # Relationships
    fleet = relationship("Fleet", back_populates="loads")
    origin_terminal = relationship("Terminal", foreign_keys=[origin_terminal_id], back_populates="loads")
    destination_terminal = relationship("Terminal", foreign_keys=[destination_terminal_id])
    assignments = relationship("Assignment", back_populates="load")


class AssignmentStatus(enum.Enum):
    """Assignment execution status."""
    PENDING = "pending"
    APPROVED = "approved"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class Assignment(BaseModel):
    """Driver-truck-load assignment."""
    
    __tablename__ = "assignments"
    
    fleet_id = Column(UUID(as_uuid=True), ForeignKey("fleets.id"), nullable=False)
    load_id = Column(UUID(as_uuid=True), ForeignKey("loads.id"), nullable=False)
    driver_id = Column(UUID(as_uuid=True), ForeignKey("drivers.id"), nullable=False)
    truck_id = Column(UUID(as_uuid=True), ForeignKey("trucks.id"), nullable=False)
    
    # Assignment details
    assignment_number = Column(String(50), nullable=False)
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.PENDING, nullable=False)
    
    # Timing
    assigned_at = Column(DateTime(timezone=True), nullable=False)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Pickup and delivery timing
    estimated_pickup_time = Column(DateTime(timezone=True), nullable=True)
    actual_pickup_time = Column(DateTime(timezone=True), nullable=True)
    estimated_delivery_time = Column(DateTime(timezone=True), nullable=True)
    actual_delivery_time = Column(DateTime(timezone=True), nullable=True)
    
    # Route information
    planned_route = Column(JSON, nullable=True)  # Route waypoints and coordinates
    actual_route = Column(JSON, nullable=True)
    route_miles = Column(Float, nullable=True)
    estimated_duration_hours = Column(Float, nullable=True)
    
    # Performance metrics
    on_time_pickup = Column(Boolean, nullable=True)
    on_time_delivery = Column(Boolean, nullable=True)
    delay_minutes = Column(Integer, default=0, nullable=False)
    
    # Financial
    driver_pay = Column(Numeric(10, 2), nullable=True)
    fuel_cost = Column(Numeric(10, 2), nullable=True)
    
    # Notes and exceptions
    assignment_notes = Column(String(1000), nullable=True)
    delivery_exceptions = Column(String(500), nullable=True)
    
    # Relationships
    fleet = relationship("Fleet", back_populates="assignments")
    load = relationship("Load", back_populates="assignments")
    driver = relationship("Driver", back_populates="assignments")
    truck = relationship("Truck", back_populates="assignments")
    events = relationship("AssignmentEvent", back_populates="assignment")


class AssignmentEventType(enum.Enum):
    """Assignment event types."""
    ASSIGNED = "assigned"
    APPROVED = "approved"
    DISPATCHED = "dispatched"
    EN_ROUTE_PICKUP = "en_route_pickup"
    ARRIVED_PICKUP = "arrived_pickup"
    LOADING_STARTED = "loading_started"
    LOADING_COMPLETED = "loading_completed"
    DEPARTED_PICKUP = "departed_pickup"
    EN_ROUTE_DELIVERY = "en_route_delivery"
    ARRIVED_DELIVERY = "arrived_delivery"
    UNLOADING_STARTED = "unloading_started"
    UNLOADING_COMPLETED = "unloading_completed"
    DELIVERY_COMPLETED = "delivery_completed"
    DELAY_DETECTED = "delay_detected"
    BREAKDOWN = "breakdown"
    HOS_VIOLATION = "hos_violation"
    WEATHER_DELAY = "weather_delay"
    CUSTOMER_DELAY = "customer_delay"


class AssignmentEvent(BaseModel):
    """Assignment lifecycle events."""
    
    __tablename__ = "assignment_events"
    
    assignment_id = Column(UUID(as_uuid=True), ForeignKey("assignments.id"), nullable=False)
    
    # Event details
    event_type = Column(Enum(AssignmentEventType), nullable=False)
    event_time = Column(DateTime(timezone=True), nullable=False)
    description = Column(String(500), nullable=True)
    
    # Location
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_description = Column(String(200), nullable=True)
    
    # Event data
    event_data = Column(JSON, nullable=True)  # Additional event-specific data
    
    # Relationships
    assignment = relationship("Assignment", back_populates="events")


class HOSLog(BaseModel):
    """Hours of Service log entries."""
    
    __tablename__ = "hos_logs"
    
    driver_id = Column(UUID(as_uuid=True), ForeignKey("drivers.id"), nullable=False)
    assignment_id = Column(UUID(as_uuid=True), ForeignKey("assignments.id"), nullable=True)
    
    # Log entry details
    log_time = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(20), nullable=False)  # off_duty, sleeper, driving, on_duty
    location = Column(String(200), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Hours tracking
    driving_hours = Column(Float, default=0.0, nullable=False)
    on_duty_hours = Column(Float, default=0.0, nullable=False)
    
    # Notes
    remarks = Column(String(500), nullable=True)
    
    # Relationships
    driver = relationship("Driver", back_populates="hos_logs")
    assignment = relationship("Assignment")
