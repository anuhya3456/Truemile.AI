"""
Fleet-related domain models.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Float, Boolean, Enum, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import enum

from .base import BaseModel


class FleetStatus(enum.Enum):
    """Fleet operational status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    SUSPENDED = "suspended"


class Terminal(BaseModel):
    """Terminal/depot location."""
    
    __tablename__ = "terminals"
    
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=False)
    state = Column(String(50), nullable=False)
    zip_code = Column(String(20), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timezone = Column(String(50), nullable=False)
    capacity = Column(Integer, nullable=True)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    trucks = relationship("Truck", back_populates="home_terminal")
    drivers = relationship("Driver", back_populates="home_terminal")
    loads = relationship("Load", back_populates="origin_terminal")


class Fleet(BaseModel):
    """Fleet organization."""
    
    __tablename__ = "fleets"
    
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    status = Column(Enum(FleetStatus), default=FleetStatus.ACTIVE, nullable=False)
    description = Column(String(500), nullable=True)
    primary_terminal_id = Column(UUID(as_uuid=True), ForeignKey("terminals.id"), nullable=True)
    
    # Configuration
    max_driving_hours_per_day = Column(Float, default=11.0, nullable=False)
    max_on_duty_hours_per_day = Column(Float, default=14.0, nullable=False)
    max_driving_hours_per_week = Column(Float, default=60.0, nullable=False)
    min_break_minutes = Column(Integer, default=30, nullable=False)
    
    # Optimization settings
    optimization_enabled = Column(Boolean, default=True, nullable=False)
    auto_reoptimize = Column(Boolean, default=True, nullable=False)
    reoptimize_interval_minutes = Column(Integer, default=60, nullable=False)
    
    # Relationships
    primary_terminal = relationship("Terminal", foreign_keys=[primary_terminal_id])
    trucks = relationship("Truck", back_populates="fleet")
    drivers = relationship("Driver", back_populates="fleet")
    loads = relationship("Load", back_populates="fleet")
    assignments = relationship("Assignment", back_populates="fleet")


class TruckStatus(enum.Enum):
    """Truck operational status."""
    AVAILABLE = "available"
    IN_TRANSIT = "in_transit"
    LOADING = "loading"
    UNLOADING = "unloading"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"
    BREAKDOWN = "breakdown"


class Truck(BaseModel):
    """Truck/vehicle entity."""
    
    __tablename__ = "trucks"
    
    fleet_id = Column(UUID(as_uuid=True), ForeignKey("fleets.id"), nullable=False)
    home_terminal_id = Column(UUID(as_uuid=True), ForeignKey("terminals.id"), nullable=False)
    
    # Vehicle information
    unit_number = Column(String(20), nullable=False)
    license_plate = Column(String(20), nullable=False)
    vin = Column(String(17), unique=True, nullable=True)
    make = Column(String(50), nullable=True)
    model = Column(String(50), nullable=True)
    year = Column(Integer, nullable=True)
    
    # Status and location
    status = Column(Enum(TruckStatus), default=TruckStatus.AVAILABLE, nullable=False)
    current_latitude = Column(Float, nullable=True)
    current_longitude = Column(Float, nullable=True)
    current_location = Column(String(200), nullable=True)
    last_gps_update = Column(DateTime(timezone=True), nullable=True)
    
    # Specifications
    capacity_weight = Column(Float, nullable=True)  # pounds
    capacity_volume = Column(Float, nullable=True)  # cubic feet
    trailer_type = Column(String(50), nullable=True)
    hazmat_certified = Column(Boolean, default=False, nullable=False)
    refrigerated = Column(Boolean, default=False, nullable=False)
    
    # Maintenance
    last_maintenance_date = Column(DateTime(timezone=True), nullable=True)
    next_maintenance_date = Column(DateTime(timezone=True), nullable=True)
    maintenance_interval_miles = Column(Integer, nullable=True)
    current_mileage = Column(Integer, nullable=True)
    
    # Telemetry
    fuel_level = Column(Float, nullable=True)  # percentage
    engine_hours = Column(Float, nullable=True)
    
    # Relationships
    fleet = relationship("Fleet", back_populates="trucks")
    home_terminal = relationship("Terminal", back_populates="trucks")
    assignments = relationship("Assignment", back_populates="truck")
    maintenance_events = relationship("MaintenanceEvent", back_populates="truck")


class DriverStatus(enum.Enum):
    """Driver availability status."""
    AVAILABLE = "available"
    DRIVING = "driving"
    ON_DUTY = "on_duty"
    OFF_DUTY = "off_duty"
    SLEEPER = "sleeper"
    SICK = "sick"
    VACATION = "vacation"
    SUSPENDED = "suspended"


class Driver(BaseModel):
    """Driver entity."""
    
    __tablename__ = "drivers"
    
    fleet_id = Column(UUID(as_uuid=True), ForeignKey("fleets.id"), nullable=False)
    home_terminal_id = Column(UUID(as_uuid=True), ForeignKey("terminals.id"), nullable=False)
    
    # Personal information
    employee_id = Column(String(20), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    
    # License and certifications
    cdl_number = Column(String(20), nullable=False)
    cdl_state = Column(String(2), nullable=False)
    cdl_class = Column(String(5), nullable=True)
    cdl_expiration = Column(DateTime(timezone=True), nullable=True)
    hazmat_endorsement = Column(Boolean, default=False, nullable=False)
    doubles_endorsement = Column(Boolean, default=False, nullable=False)
    tanker_endorsement = Column(Boolean, default=False, nullable=False)
    
    # Status and availability
    status = Column(Enum(DriverStatus), default=DriverStatus.AVAILABLE, nullable=False)
    current_latitude = Column(Float, nullable=True)
    current_longitude = Column(Float, nullable=True)
    current_location = Column(String(200), nullable=True)
    
    # Hours of Service (HOS)
    driving_hours_today = Column(Float, default=0.0, nullable=False)
    on_duty_hours_today = Column(Float, default=0.0, nullable=False)
    driving_hours_week = Column(Float, default=0.0, nullable=False)
    last_cycle_reset = Column(DateTime(timezone=True), nullable=True)
    next_available_time = Column(DateTime(timezone=True), nullable=True)
    
    # Preferences
    home_terminal_preference = Column(Boolean, default=True, nullable=False)
    max_consecutive_days = Column(Integer, default=7, nullable=True)
    preferred_routes = Column(JSON, nullable=True)  # Array of preferred route types
    
    # Performance metrics
    on_time_percentage = Column(Float, default=95.0, nullable=False)
    average_mpg = Column(Float, nullable=True)
    safety_score = Column(Float, default=100.0, nullable=False)
    
    # Relationships
    fleet = relationship("Fleet", back_populates="drivers")
    home_terminal = relationship("Terminal", back_populates="drivers")
    assignments = relationship("Assignment", back_populates="driver")
    hos_logs = relationship("HOSLog", back_populates="driver")


class MaintenanceEvent(BaseModel):
    """Maintenance and repair events."""
    
    __tablename__ = "maintenance_events"
    
    truck_id = Column(UUID(as_uuid=True), ForeignKey("trucks.id"), nullable=False)
    
    # Event details
    event_type = Column(String(50), nullable=False)  # breakdown, scheduled, inspection
    description = Column(String(1000), nullable=True)
    priority = Column(String(20), default="medium", nullable=False)  # low, medium, high, critical
    
    # Status and timing
    status = Column(String(20), default="pending", nullable=False)  # pending, in_progress, completed
    reported_at = Column(DateTime(timezone=True), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    estimated_completion = Column(DateTime(timezone=True), nullable=True)
    
    # Location
    location = Column(String(200), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    # Cost and impact
    estimated_cost = Column(Float, nullable=True)
    actual_cost = Column(Float, nullable=True)
    downtime_hours = Column(Float, nullable=True)
    
    # Relationships
    truck = relationship("Truck", back_populates="maintenance_events")
