"""
Approval-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class ApprovalCreate(BaseModel):
    """Schema for creating approval requests."""
    approval_type: str = Field(..., description="Type of approval")
    title: str = Field(..., description="Approval title")
    description: str = Field(..., description="Approval description")
    request_data: Dict[str, Any] = Field(default_factory=dict, description="Request data")
    required_approvers: int = Field(default=1, description="Number of required approvers")
    priority: str = Field(default="normal", description="Approval priority")
    due_date: Optional[datetime] = Field(None, description="Due date")


class ApprovalUpdate(BaseModel):
    """Schema for updating approval requests."""
    title: Optional[str] = Field(None, description="Approval title")
    description: Optional[str] = Field(None, description="Approval description")
    priority: Optional[str] = Field(None, description="Approval priority")
    due_date: Optional[datetime] = Field(None, description="Due date")


class ApprovalResponse(BaseModel):
    """Schema for approval response."""
    id: str
    approval_type: str
    title: str
    description: str
    request_data: Dict[str, Any]
    requester_id: str
    status: str
    priority: str
    required_approvers: int
    current_approvers: int
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ApprovalListResponse(BaseModel):
    """Schema for approval list response."""
    approvals: List[ApprovalResponse]
    total_count: int
    limit: int
    offset: int


class ApprovalStatsResponse(BaseModel):
    """Schema for approval statistics response."""
    total_requests: int
    approved_requests: int
    rejected_requests: int
    pending_requests: int
    average_approval_time_hours: float
    approval_types: Dict[str, int]
    from_date: Optional[datetime]
    to_date: Optional[datetime]
