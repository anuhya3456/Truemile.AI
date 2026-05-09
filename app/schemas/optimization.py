"""
Optimization-related Pydantic schemas.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class OptimizationRequest(BaseModel):
    """Schema for optimization requests."""
    optimization_type: str = Field(..., description="Type of optimization")
    parameters: Dict[str, Any] = Field(..., description="Optimization parameters")
    constraints: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Optimization constraints")
    priority: str = Field(default="normal", description="Optimization priority")
    max_results: Optional[int] = Field(default=10, description="Maximum number of results")


class OptimizationResponse(BaseModel):
    """Schema for optimization response."""
    run_id: str
    status: str
    optimization_type: str
    started_at: datetime
    completed_at: Optional[datetime]
    execution_time: Optional[float]
    result: Optional[Dict[str, Any]]
    error: Optional[str]
    message: Optional[str]
    
    class Config:
        from_attributes = True


class OptimizationHistoryResponse(BaseModel):
    """Schema for optimization history response."""
    runs: List[OptimizationResponse]
    total_count: int
    limit: int
    offset: int


class OptimizationStatsResponse(BaseModel):
    """Schema for optimization statistics response."""
    total_runs: int
    successful_runs: int
    failed_runs: int
    average_execution_time: float
    optimization_types: Dict[str, int]
    from_date: Optional[datetime]
    to_date: Optional[datetime]


class OptimizationRecommendation(BaseModel):
    """Schema for optimization recommendation."""
    id: str
    type: str
    score: float
    confidence: float
    data: Dict[str, Any]
    explanation: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
