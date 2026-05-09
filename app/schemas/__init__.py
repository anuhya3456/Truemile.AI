"""
Pydantic schemas package.
"""
from app.schemas.events import EventCreate, EventResponse, EventListResponse, EventStatsResponse
from app.schemas.optimization import OptimizationRequest, OptimizationResponse, OptimizationHistoryResponse, OptimizationStatsResponse
from app.schemas.fleet import FleetCreate, FleetResponse, FleetListResponse, DriverCreate, DriverResponse, DriverListResponse, TruckCreate, TruckResponse, TruckListResponse, FleetScheduleResponse, FleetStatsResponse
from app.schemas.loads import LoadCreate, LoadResponse, LoadListResponse, AssignmentCreate, AssignmentResponse, AssignmentListResponse, LoadStatsResponse
from app.schemas.approvals import ApprovalCreate, ApprovalResponse, ApprovalListResponse, ApprovalStatsResponse
from app.schemas.workflows import WorkflowExecuteRequest, WorkflowResponse, WorkflowListResponse, WorkflowStepResponse, WorkflowStatsResponse

__all__ = [
    # Events
    "EventCreate", "EventResponse", "EventListResponse", "EventStatsResponse",
    # Optimization
    "OptimizationRequest", "OptimizationResponse", "OptimizationHistoryResponse", "OptimizationStatsResponse",
    # Fleet
    "FleetCreate", "FleetResponse", "FleetListResponse", "DriverCreate", "DriverResponse", "DriverListResponse", 
    "TruckCreate", "TruckResponse", "TruckListResponse", "FleetScheduleResponse", "FleetStatsResponse",
    # Loads
    "LoadCreate", "LoadResponse", "LoadListResponse", "AssignmentCreate", "AssignmentResponse", "AssignmentListResponse", "LoadStatsResponse",
    # Approvals
    "ApprovalCreate", "ApprovalResponse", "ApprovalListResponse", "ApprovalStatsResponse",
    # Workflows
    "WorkflowExecuteRequest", "WorkflowResponse", "WorkflowListResponse", "WorkflowStepResponse", "WorkflowStatsResponse"
]
