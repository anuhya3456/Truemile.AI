"""
All database models for the TrueMile Fleet Optimization System.
"""

from .base import Base
from .fleet import (
    Fleet,
    FleetStatus,
    Terminal,
    Truck,
    TruckStatus,
    Driver,
    DriverStatus,
    MaintenanceEvent,
)
from .operations import (
    Load,
    LoadStatus,
    LoadPriority,
    Assignment,
    AssignmentStatus,
    AssignmentEvent,
    AssignmentEventType,
    HOSLog,
)
from .workflows import (
    Event,
    EventType,
    Workflow,
    WorkflowStatus,
    WorkflowType,
    WorkflowStep,
    WorkflowStepStatus,
    Approval,
    ApprovalStatus,
    ApprovalType,
    OptimizationRun,
)

__all__ = [
    # Base
    "Base",
    
    # Fleet models
    "Fleet",
    "FleetStatus",
    "Terminal",
    "Truck",
    "TruckStatus",
    "Driver",
    "DriverStatus",
    "MaintenanceEvent",
    
    # Operations models
    "Load",
    "LoadStatus",
    "LoadPriority",
    "Assignment",
    "AssignmentStatus",
    "AssignmentEvent",
    "AssignmentEventType",
    "HOSLog",
    
    # Workflow models
    "Event",
    "EventType",
    "Workflow",
    "WorkflowStatus",
    "WorkflowType",
    "WorkflowStep",
    "WorkflowStepStatus",
    "Approval",
    "ApprovalStatus",
    "ApprovalType",
    "OptimizationRun",
]
