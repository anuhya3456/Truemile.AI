"""
Load-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


# Load schemas
class LoadCreate(BaseModel):
    """Schema for creating loads."""
    load_number: str = Field(..., description="Load number")
    customer_name: str = Field(..., description="Customer name")
    origin_address: str = Field(..., description="Origin address")
    origin_city: str = Field(..., description="Origin city")
    origin_state: str = Field(..., description="Origin state")
    origin_zip: str = Field(..., description="Origin ZIP code")
    origin_latitude: float = Field(..., description="Origin latitude")
    origin_longitude: float = Field(..., description="Origin longitude")
    destination_address: str = Field(..., description="Destination address")
    destination_city: str = Field(..., description="Destination city")
    destination_state: str = Field(..., description="Destination state")
    destination_zip: str = Field(..., description="Destination ZIP code")
    destination_latitude: float = Field(..., description="Destination latitude")
    destination_longitude: float = Field(..., description="Destination longitude")
    weight: int = Field(..., description="Weight in pounds")
    commodity_type: str = Field(..., description="Commodity type")
    hazardous_material: bool = Field(default=False, description="Hazardous material")
    temperature_controlled: bool = Field(default=False, description="Temperature controlled")
    required_equipment: str = Field(..., description="Required equipment")
    priority: str = Field(default="normal", description="Load priority")
    revenue: float = Field(..., description="Load revenue")
    estimated_miles: Optional[int] = Field(None, description="Estimated miles")


class LoadUpdate(BaseModel):
    """Schema for updating loads."""
    customer_name: Optional[str] = Field(None, description="Customer name")
    weight: Optional[int] = Field(None, description="Weight in pounds")
    commodity_type: Optional[str] = Field(None, description="Commodity type")
    priority: Optional[str] = Field(None, description="Load priority")
    revenue: Optional[float] = Field(None, description="Load revenue")
    status: Optional[str] = Field(None, description="Load status")


class LoadResponse(BaseModel):
    """Schema for load response."""
    id: str
    load_number: str
    customer_name: str
    origin_address: str
    origin_city: str
    origin_state: str
    origin_zip: str
    origin_latitude: float
    origin_longitude: float
    destination_address: str
    destination_city: str
    destination_state: str
    destination_zip: str
    destination_latitude: float
    destination_longitude: float
    weight: int
    commodity_type: str
    hazardous_material: bool
    temperature_controlled: bool
    required_equipment: str
    priority: str
    revenue: float
    estimated_miles: Optional[int]
    status: str
    assigned: bool
    current_assignment_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LoadListResponse(BaseModel):
    """Schema for load list response."""
    loads: List[LoadResponse]
    total_count: int
    limit: int
    offset: int


# Assignment schemas
class AssignmentCreate(BaseModel):
    """Schema for creating assignments."""
    assignment_number: str = Field(..., description="Assignment number")
    driver_id: str = Field(..., description="Driver ID")
    truck_id: str = Field(..., description="Truck ID")
    estimated_pickup_time: datetime = Field(..., description="Estimated pickup time")
    estimated_delivery_time: datetime = Field(..., description="Estimated delivery time")
    driver_pay: float = Field(..., description="Driver pay")
    route_miles: Optional[int] = Field(None, description="Route miles")


class AssignmentUpdate(BaseModel):
    """Schema for updating assignments."""
    estimated_pickup_time: Optional[datetime] = Field(None, description="Estimated pickup time")
    estimated_delivery_time: Optional[datetime] = Field(None, description="Estimated delivery time")
    driver_pay: Optional[float] = Field(None, description="Driver pay")
    route_miles: Optional[int] = Field(None, description="Route miles")
    status: Optional[str] = Field(None, description="Assignment status")


class AssignmentResponse(BaseModel):
    """Schema for assignment response."""
    id: str
    assignment_number: str
    load_id: str
    driver_id: str
    truck_id: str
    estimated_pickup_time: datetime
    estimated_delivery_time: datetime
    actual_pickup_time: Optional[datetime]
    actual_delivery_time: Optional[datetime]
    driver_pay: float
    route_miles: Optional[int]
    status: str
    approved: bool
    approved_at: Optional[datetime]
    approved_by: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AssignmentListResponse(BaseModel):
    """Schema for assignment list response."""
    assignments: List[AssignmentResponse]
    total_count: int
    limit: int
    offset: int


# Load stats
class LoadStatsResponse(BaseModel):
    """Schema for load statistics response."""
    total_loads: int
    assigned_loads: int
    unassigned_loads: int
    completed_loads: int
    cancelled_loads: int
    total_revenue: float
    average_revenue_per_load: float
    on_time_delivery_rate: float
    from_date: Optional[datetime]
    to_date: Optional[datetime]
