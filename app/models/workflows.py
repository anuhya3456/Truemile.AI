"""
Workflow and event system models.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Float, Boolean, Enum, ForeignKey, JSON, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import enum

from .base import BaseModel


class EventType(enum.Enum):
    """System event types."""
    TRUCK_BREAKDOWN = "truck_breakdown"
    DRIVER_UNAVAILABLE = "driver_unavailable"
    LOAD_CREATED = "load_created"
    LOAD_CANCELLED = "load_cancelled"
    DELAY_DETECTED = "delay_detected"
    OPTIMIZATION_REQUESTED = "optimization_requested"
    APPROVAL_RECEIVED = "approval_received"
    APPROVAL_REJECTED = "approval_rejected"
    HOS_VIOLATION_RISK = "hos_violation_risk"
    MAINTENANCE_DUE = "maintenance_due"
    WEATHER_ALERT = "weather_alert"
    ROUTE_DEVIATION = "route_deviation"
    REVENUE_GAP = "revenue_gap"


class Event(BaseModel):
    """System events for event-driven architecture."""
    
    __tablename__ = "events"
    
    # Event identification
    event_id = Column(String(100), unique=True, nullable=False, index=True)
    event_type = Column(Enum(EventType), nullable=False, index=True)
    source = Column(String(100), nullable=False)  # Source system or integration
    
    # Event data
    entity_type = Column(String(50), nullable=False)  # truck, driver, load, etc.
    entity_id = Column(String(100), nullable=False, index=True)
    event_data = Column(JSON, nullable=False)
    
    # Event processing
    processed_at = Column(DateTime(timezone=True), nullable=True)
    processing_status = Column(String(20), default="pending", nullable=False)  # pending, processing, completed, failed
    processing_attempts = Column(Integer, default=0, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Event metadata
    correlation_id = Column(String(100), nullable=True, index=True)
    causation_id = Column(String(100), nullable=True)  # Event that caused this event
    version = Column(String(20), default="1.0", nullable=False)
    
    # Relationships
    workflows = relationship("Workflow", back_populates="trigger_event")


class WorkflowStatus(enum.Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class WorkflowType(enum.Enum):
    """Workflow types."""
    TRUCK_BREAKDOWN_RECOVERY = "truck_breakdown_recovery"
    DRIVER_REASSIGNMENT = "driver_reassignment"
    DELAY_HANDLING = "delay_handling"
    REVENUE_GAP_FILLING = "revenue_gap_filling"
    BROKER_NEGOTIATION = "broker_negotiation"
    SCHEDULE_REPAIR = "schedule_repair"
    HOS_COMPLIANCE = "hos_compliance"
    MAINTENANCE_SCHEDULING = "maintenance_scheduling"


class Workflow(BaseModel):
    """Orchestration workflow instances."""
    
    __tablename__ = "workflows"
    
    # Workflow identification
    workflow_id = Column(String(100), unique=True, nullable=False, index=True)
    workflow_type = Column(Enum(WorkflowType), nullable=False, index=True)
    trigger_event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), nullable=True)
    
    # Workflow state
    status = Column(Enum(WorkflowStatus), default=WorkflowStatus.PENDING, nullable=False)
    current_step = Column(String(100), nullable=True)
    step_data = Column(JSON, nullable=True)  # Data for current step
    
    # Timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    timeout_at = Column(DateTime(timezone=True), nullable=True)
    
    # Configuration
    config = Column(JSON, nullable=True)  # Workflow configuration
    context = Column(JSON, nullable=True)  # Workflow execution context
    
    # Error handling
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)
    max_retries = Column(Integer, default=3, nullable=False)
    
    # Relationships
    trigger_event = relationship("Event", back_populates="workflows")
    steps = relationship("WorkflowStep", back_populates="workflow")
    approvals = relationship("Approval", back_populates="workflow")


class WorkflowStepStatus(enum.Enum):
    """Workflow step status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class WorkflowStep(BaseModel):
    """Individual workflow steps."""
    
    __tablename__ = "workflow_steps"
    
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    
    # Step identification
    step_name = Column(String(100), nullable=False)
    step_order = Column(Integer, nullable=False)
    step_type = Column(String(50), nullable=False)  # task, approval, condition, etc.
    
    # Step state
    status = Column(Enum(WorkflowStepStatus), default=WorkflowStepStatus.PENDING, nullable=False)
    
    # Timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Step data
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    config = Column(JSON, nullable=True)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)
    
    # Dependencies
    depends_on = Column(JSON, nullable=True)  # Array of step names this step depends on
    
    # Relationships
    workflow = relationship("Workflow", back_populates="steps")


class ApprovalStatus(enum.Enum):
    """Approval request status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class ApprovalType(enum.Enum):
    """Approval request types."""
    DRIVER_REASSIGNMENT = "driver_reassignment"
    SCHEDULE_CHANGE = "schedule_change"
    BROKER_NEGOTIATION = "broker_negotiation"
    LOAD_CANCELLATION = "load_cANCELLATION"
    EMERGENCY_DISPATCH = "emergency_dispatch"
    COST_OVERRIDE = "cost_override"


class Approval(BaseModel):
    """Human-in-the-loop approval requests."""
    
    __tablename__ = "approvals"
    
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=True)
    
    # Approval identification
    approval_id = Column(String(100), unique=True, nullable=False, index=True)
    approval_type = Column(Enum(ApprovalType), nullable=False, index=True)
    
    # Approval details
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    request_data = Column(JSON, nullable=False)  # Data being approved
    
    # Status and timing
    status = Column(Enum(ApprovalStatus), default=ApprovalStatus.PENDING, nullable=False)
    requested_at = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    
    # People involved
    requested_by = Column(String(100), nullable=False)
    approved_by = Column(String(100), nullable=True)
    comments = Column(Text, nullable=True)
    
    # Approval configuration
    required_approvers = Column(Integer, default=1, nullable=False)
    auto_approve_after_minutes = Column(Integer, nullable=True)
    escalation_rules = Column(JSON, nullable=True)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="approvals")


class OptimizationRun(BaseModel):
    """Optimization execution records."""
    
    __tablename__ = "optimization_runs"
    
    # Run identification
    run_id = Column(String(100), unique=True, nullable=False, index=True)
    optimization_type = Column(String(50), nullable=False)  # assignment, routing, scheduling
    
    # Trigger information
    trigger_type = Column(String(50), nullable=False)  # manual, event, scheduled
    trigger_event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), nullable=True)
    
    # Optimization parameters
    parameters = Column(JSON, nullable=True)
    constraints = Column(JSON, nullable=True)
    objective_weights = Column(JSON, nullable=True)
    
    # Execution details
    status = Column(String(20), default="pending", nullable=False)  # pending, running, completed, failed
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Results
    recommendations = Column(JSON, nullable=True)
    metrics = Column(JSON, nullable=True)
    score_improvement = Column(Float, nullable=True)
    
    # Processing details
    iterations = Column(Integer, nullable=True)
    convergence_achieved = Column(Boolean, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    trigger_event = relationship("Event")
