"""
Workflow-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class WorkflowExecuteRequest(BaseModel):
    """Schema for workflow execution requests."""
    trigger_event: Dict[str, Any] = Field(..., description="Trigger event data")
    initial_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Initial workflow data")
    priority: str = Field(default="normal", description="Workflow priority")


class WorkflowResponse(BaseModel):
    """Schema for workflow response."""
    workflow_id: str
    workflow_type: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime]
    execution_time: Optional[float]
    current_step: int
    total_steps: int
    result: Optional[Dict[str, Any]]
    error: Optional[str]
    message: Optional[str]
    
    class Config:
        from_attributes = True


class WorkflowListResponse(BaseModel):
    """Schema for workflow list response."""
    workflows: List[WorkflowResponse]
    total_count: int
    limit: int
    offset: int


class WorkflowStepResponse(BaseModel):
    """Schema for workflow step response."""
    id: str
    workflow_id: str
    step_type: str
    step_name: str
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    execution_time: Optional[float]
    result: Optional[Dict[str, Any]]
    error: Optional[str]
    retry_count: int
    
    class Config:
        from_attributes = True


class WorkflowStatsResponse(BaseModel):
    """Schema for workflow statistics response."""
    total_executions: int
    completed_executions: int
    failed_executions: int
    cancelled_executions: int
    active_executions: int
    average_execution_time_minutes: float
    workflow_types: Dict[str, int]
    from_date: Optional[datetime]
    to_date: Optional[datetime]
