"""
Fleet-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


# Fleet schemas
class FleetCreate(BaseModel):
    """Schema for creating fleets."""
    name: str = Field(..., description="Fleet name")
    code: str = Field(..., description="Fleet code")
    description: Optional[str] = Field(None, description="Fleet description")
    max_driving_hours_per_day: float = Field(default=11.0, description="Max driving hours per day")
    max_on_duty_hours_per_day: float = Field(default=14.0, description="Max on-duty hours per day")
    max_driving_hours_per_week: float = Field(default=60.0, description="Max driving hours per week")
    optimization_enabled: bool = Field(default=True, description="Enable optimization")
    auto_reoptimize: bool = Field(default=True, description="Auto reoptimize")
    reoptimize_interval_minutes: int = Field(default=60, description="Reoptimize interval in minutes")


class FleetUpdate(BaseModel):
    """Schema for updating fleets."""
    name: Optional[str] = Field(None, description="Fleet name")
    description: Optional[str] = Field(None, description="Fleet description")
    max_driving_hours_per_day: Optional[float] = Field(None, description="Max driving hours per day")
    max_on_duty_hours_per_day: Optional[float] = Field(None, description="Max on-duty hours per day")
    max_driving_hours_per_week: Optional[float] = Field(None, description="Max driving hours per week")
    optimization_enabled: Optional[bool] = Field(None, description="Enable optimization")
    auto_reoptimize: Optional[bool] = Field(None, description="Auto reoptimize")
    reoptimize_interval_minutes: Optional[int] = Field(None, description="Reoptimize interval in minutes")


class FleetResponse(BaseModel):
    """Schema for fleet response."""
    id: str
    name: str
    code: str
    description: Optional[str]
    max_driving_hours_per_day: float
    max_on_duty_hours_per_day: float
    max_driving_hours_per_week: float
    optimization_enabled: bool
    auto_reoptimize: bool
    reoptimize_interval_minutes: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class FleetListResponse(BaseModel):
    """Schema for fleet list response."""
    fleets: List[FleetResponse]
    total_count: int
    limit: int
    offset: int


# Driver schemas
class DriverCreate(BaseModel):
    """Schema for creating drivers."""
    employee_id: str = Field(..., description="Employee ID")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    phone: str = Field(..., description="Phone number")
    email: str = Field(..., description="Email address")
    cdl_number: str = Field(..., description="CDL number")
    cdl_state: str = Field(..., description="CDL state")
    hazmat_endorsement: bool = Field(default=False, description="Hazmat endorsement")
    doubles_endorsement: bool = Field(default=False, description="Doubles endorsement")
    tanker_endorsement: bool = Field(default=False, description="Tanker endorsement")
    home_terminal_id: Optional[str] = Field(None, description="Home terminal ID")


class DriverUpdate(BaseModel):
    """Schema for updating drivers."""
    first_name: Optional[str] = Field(None, description="First name")
    last_name: Optional[str] = Field(None, description="Last name")
    phone: Optional[str] = Field(None, description="Phone number")
    email: Optional[str] = Field(None, description="Email address")
    hazmat_endorsement: Optional[bool] = Field(None, description="Hazmat endorsement")
    doubles_endorsement: Optional[bool] = Field(None, description="Doubles endorsement")
    tanker_endorsement: Optional[bool] = Field(None, description="Tanker endorsement")
    status: Optional[str] = Field(None, description="Driver status")


class DriverResponse(BaseModel):
    """Schema for driver response."""
    id: str
    employee_id: str
    first_name: str
    last_name: str
    phone: str
    email: str
    cdl_number: str
    cdl_state: str
    hazmat_endorsement: bool
    doubles_endorsement: bool
    tanker_endorsement: bool
    status: str
    available: bool
    home_terminal_id: Optional[str]
    current_location: Optional[Dict[str, Any]]
    current_assignment_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DriverListResponse(BaseModel):
    """Schema for driver list response."""
    drivers: List[DriverResponse]
    total_count: int
    limit: int
    offset: int


# Truck schemas
class TruckCreate(BaseModel):
    """Schema for creating trucks."""
    unit_number: str = Field(..., description="Unit number")
    license_plate: str = Field(..., description="License plate")
    vin: str = Field(..., description="VIN")
    make: str = Field(..., description="Make")
    model: str = Field(..., description="Model")
    year: int = Field(..., description="Year")
    capacity_weight: int = Field(..., description="Capacity weight in pounds")
    trailer_type: str = Field(..., description="Trailer type")
    hazmat_certified: bool = Field(default=False, description="Hazmat certified")
    refrigerated: bool = Field(default=False, description="Refrigerated")
    home_terminal_id: Optional[str] = Field(None, description="Home terminal ID")


class TruckUpdate(BaseModel):
    """Schema for updating trucks."""
    license_plate: Optional[str] = Field(None, description="License plate")
    capacity_weight: Optional[int] = Field(None, description="Capacity weight in pounds")
    trailer_type: Optional[str] = Field(None, description="Trailer type")
    hazmat_certified: Optional[bool] = Field(None, description="Hazmat certified")
    refrigerated: Optional[bool] = Field(None, description="Refrigerated")
    status: Optional[str] = Field(None, description="Truck status")


class TruckResponse(BaseModel):
    """Schema for truck response."""
    id: str
    unit_number: str
    license_plate: str
    vin: str
    make: str
    model: str
    year: int
    capacity_weight: int
    trailer_type: str
    hazmat_certified: bool
    refrigerated: bool
    status: str
    available: bool
    home_terminal_id: Optional[str]
    current_location: Optional[Dict[str, Any]]
    current_assignment_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TruckListResponse(BaseModel):
    """Schema for truck list response."""
    trucks: List[TruckResponse]
    total_count: int
    limit: int
    offset: int


# Fleet schedule and stats
class FleetScheduleResponse(BaseModel):
    """Schema for fleet schedule response."""
    fleet_id: str
    schedule_items: List[Dict[str, Any]]
    from_date: Optional[datetime]
    to_date: Optional[datetime]


class FleetStatsResponse(BaseModel):
    """Schema for fleet statistics response."""
    fleet_id: str
    total_trucks: int
    available_trucks: int
    total_drivers: int
    available_drivers: int
    active_assignments: int
    utilization_rate: float
    on_time_performance: float
