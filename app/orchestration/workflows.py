"""
Specific workflow definitions for fleet operations.
"""
from typing import Dict, Any
from datetime import datetime, timedelta

from .workflow_engine import (
    WorkflowBuilder, TaskStep, ConditionStep, ApprovalStep,
    WorkflowContext, StepResult
)
from app.optimization.engine import OptimizationEngine
from app.events.event_bus import publish_event
from app.infrastructure.logging import get_logger

logger = get_logger()


class TruckBreakdownWorkflow:
    """Workflow for handling truck breakdowns."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
        self.optimization_engine = OptimizationEngine(tenant_id)
    
    def build(self) -> "WorkflowDefinition":
        """Build truck breakdown recovery workflow."""
        
        return (WorkflowBuilder("truck_breakdown_recovery", self.tenant_id)
                .add_step(TaskStep("validate_breakdown", self._validate_breakdown))
                .add_step(TaskStep("create_maintenance_event", self._create_maintenance_event)
                         .depends_on("validate_breakdown"))
                .add_step(TaskStep("find_replacement_truck", self._find_replacement_truck)
                         .depends_on("validate_breakdown"))
                .add_step(ConditionStep("check_replacement_available", self._check_replacement_available)
                           .depends_on("find_replacement_truck"))
                .add_step(TaskStep("reassign_loads", self._reassign_loads)
                         .depends_on("check_replacement_available"))
                .add_step(ApprovalStep(
                    "approve_maintenance",
                    "maintenance_approval",
                    "Truck Maintenance Approval",
                    "Approve maintenance for broken down truck"
                ).depends_on("create_maintenance_event"))
                .add_step(TaskStep("notify_stakeholders", self._notify_stakeholders)
                         .depends_on("reassign_loads", "approve_maintenance"))
                .add_step(TaskStep("update_status", self._update_status)
                         .depends_on("notify_stakeholders"))
                .with_config(timeout_minutes=60)
                .build())
    
    async def _validate_breakdown(self, context: WorkflowContext) -> Dict[str, Any]:
        """Validate breakdown information."""
        self.logger.info("Validating breakdown information", workflow_id=context.workflow_id)
        
        trigger_event = context.trigger_event
        truck_id = trigger_event.get("entity_id")
        breakdown_data = trigger_event.get("data", {})
        
        # Validate required fields
        if not truck_id:
            raise ValueError("Truck ID is required")
        
        if not breakdown_data.get("location"):
            raise ValueError("Breakdown location is required")
        
        return {
            "truck_id": truck_id,
            "breakdown_data": breakdown_data,
            "validation_passed": True
        }
    
    async def _create_maintenance_event(self, context: WorkflowContext) -> Dict[str, Any]:
        """Create maintenance event for the breakdown."""
        validation_result = context.get_step_result("validate_breakdown")
        truck_id = validation_result["truck_id"]
        breakdown_data = validation_result["breakdown_data"]
        
        self.logger.info(
            "Creating maintenance event",
            truck_id=truck_id,
            workflow_id=context.workflow_id,
        )
        
        # In a real system, this would create a MaintenanceEvent record
        maintenance_id = f"maintenance_{truck_id}_{int(datetime.utcnow().timestamp())}"
        
        return {
            "maintenance_id": maintenance_id,
            "truck_id": truck_id,
            "event_type": "breakdown",
            "priority": breakdown_data.get("priority", "high"),
            "location": breakdown_data.get("location"),
        }
    
    async def _find_replacement_truck(self, context: WorkflowContext) -> Dict[str, Any]:
        """Find replacement truck for affected loads."""
        validation_result = context.get_step_result("validate_breakdown")
        truck_id = validation_result["truck_id"]
        
        self.logger.info(
            "Finding replacement truck",
            broken_truck_id=truck_id,
            workflow_id=context.workflow_id,
        )
        
        # In a real system, this would query for available trucks
        # For now, simulate finding a replacement
        replacement_truck_id = f"replacement_truck_{int(datetime.utcnow().timestamp())}"
        
        return {
            "replacement_truck_id": replacement_truck_id,
            "available": True,
            "estimated_availability": datetime.utcnow() + timedelta(hours=2),
        }
    
    async def _check_replacement_available(self, context: WorkflowContext) -> bool:
        """Check if replacement truck is available."""
        replacement_result = context.get_step_result("find_replacement_truck")
        return replacement_result.get("available", False)
    
    async def _reassign_loads(self, context: WorkflowContext) -> Dict[str, Any]:
        """Reassign loads from broken truck to replacement."""
        validation_result = context.get_step_result("validate_breakdown")
        replacement_result = context.get_step_result("find_replacement_truck")
        
        broken_truck_id = validation_result["truck_id"]
        replacement_truck_id = replacement_result["replacement_truck_id"]
        
        self.logger.info(
            "Reassigning loads",
            from_truck=broken_truck_id,
            to_truck=replacement_truck_id,
            workflow_id=context.workflow_id,
        )
        
        # In a real system, this would:
        # 1. Find active assignments for the broken truck
        # 2. Create new assignments with replacement truck
        # 3. Update original assignments to cancelled
        
        return {
            "reassigned_loads": 2,  # Simulated count
            "from_truck": broken_truck_id,
            "to_truck": replacement_truck_id,
        }
    
    async def _notify_stakeholders(self, context: WorkflowContext) -> Dict[str, Any]:
        """Notify all stakeholders about the breakdown."""
        maintenance_result = context.get_step_result("create_maintenance_event")
        reassign_result = context.get_step_result("reassign_loads")
        
        self.logger.info(
            "Notifying stakeholders",
            maintenance_id=maintenance_result["maintenance_id"],
            reassigned_loads=reassign_result["reassigned_loads"],
            workflow_id=context.workflow_id,
        )
        
        # Publish notification event
        await publish_event(
            event_type="stakeholder_notified",
            entity_type="breakdown",
            entity_id=maintenance_result["maintenance_id"],
            data={
                "notification_type": "truck_breakdown",
                "maintenance_id": maintenance_result["maintenance_id"],
                "reassigned_loads": reassign_result["reassigned_loads"],
            },
            tenant_id=self.tenant_id,
            source="truck_breakdown_workflow",
        )
        
        return {"notifications_sent": True}
    
    async def _update_status(self, context: WorkflowContext) -> Dict[str, Any]:
        """Update final status of all affected entities."""
        validation_result = context.get_step_result("validate_breakdown")
        maintenance_result = context.get_step_result("create_maintenance_event")
        
        self.logger.info(
            "Updating final status",
            truck_id=validation_result["truck_id"],
            maintenance_id=maintenance_result["maintenance_id"],
            workflow_id=context.workflow_id,
        )
        
        return {
            "truck_status": "breakdown",
            "maintenance_status": "pending",
            "workflow_completed": True,
        }


class DriverReassignmentWorkflow:
    """Workflow for reassigning drivers when unavailable."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
        self.optimization_engine = OptimizationEngine(tenant_id)
    
    def build(self) -> "WorkflowDefinition":
        """Build driver reassignment workflow."""
        
        return (WorkflowBuilder("driver_reassignment", self.tenant_id)
                .add_step(TaskStep("validate_driver_status", self._validate_driver_status))
                .add_step(TaskStep("identify_affected_assignments", self._identify_affected_assignments)
                         .depends_on("validate_driver_status"))
                .add_step(TaskStep("find_replacement_drivers", self._find_replacement_drivers)
                         .depends_on("identify_affected_assignments"))
                .add_step(TaskStep("optimize_reassignments", self._optimize_reassignments)
                         .depends_on("find_replacement_drivers"))
                .add_step(ApprovalStep(
                    "approve_reassignments",
                    "driver_reassignment_approval",
                    "Driver Reassignment Approval",
                    "Approve driver reassignments due to unavailability"
                ).depends_on("optimize_reassignments"))
                .add_step(TaskStep("execute_reassignments", self._execute_reassignments)
                         .depends_on("approve_reassignments"))
                .add_step(TaskStep("notify_stakeholders", self._notify_stakeholders)
                         .depends_on("execute_reassignments"))
                .with_config(timeout_minutes=45)
                .build())
    
    async def _validate_driver_status(self, context: WorkflowContext) -> Dict[str, Any]:
        """Validate driver unavailability."""
        trigger_event = context.trigger_event
        driver_id = trigger_event.get("entity_id")
        unavailability_data = trigger_event.get("data", {})
        
        return {
            "driver_id": driver_id,
            "unavailability_reason": unavailability_data.get("status", "sick"),
            "unavailable_until": unavailability_data.get("available_until"),
        }
    
    async def _identify_affected_assignments(self, context: WorkflowContext) -> Dict[str, Any]:
        """Identify assignments affected by driver unavailability."""
        validation_result = context.get_step_result("validate_driver_status")
        driver_id = validation_result["driver_id"]
        
        # In a real system, this would query for active assignments
        affected_assignments = [
            f"assignment_{driver_id}_1",
            f"assignment_{driver_id}_2",
        ]
        
        return {
            "affected_assignments": affected_assignments,
            "count": len(affected_assignments),
        }
    
    async def _find_replacement_drivers(self, context: WorkflowContext) -> Dict[str, Any]:
        """Find available replacement drivers."""
        affected_result = context.get_step_result("identify_affected_assignments")
        
        # In a real system, this would query for available drivers
        replacement_drivers = [
            f"driver_replacement_{i}" for i in range(3)
        ]
        
        return {
            "replacement_drivers": replacement_drivers,
            "available_count": len(replacement_drivers),
        }
    
    async def _optimize_reassignments(self, context: WorkflowContext) -> Dict[str, Any]:
        """Optimize driver reassignments."""
        affected_result = context.get_step_result("identify_affected_assignments")
        replacement_result = context.get_step_result("find_replacement_drivers")
        
        # Run optimization to find best assignments
        optimization_result = await self.optimization_engine.optimize_fleet_rebalancing(
            time_window_hours=24
        )
        
        return {
            "optimization_result": optimization_result.recommendations,
            "optimized_assignments": len(optimization_result.recommendations),
        }
    
    async def _execute_reassignments(self, context: WorkflowContext) -> Dict[str, Any]:
        """Execute the approved reassignments."""
        optimization_result = context.get_step_result("optimize_reassignments")
        
        # In a real system, this would create new Assignment records
        executed_assignments = optimization_result["optimized_assignments"]
        
        return {
            "executed_assignments": executed_assignments,
            "status": "completed",
        }
    
    async def _notify_stakeholders(self, context: WorkflowContext) -> Dict[str, Any]:
        """Notify stakeholders about reassignments."""
        execution_result = context.get_step_result("execute_reassignments")
        
        await publish_event(
            event_type="stakeholder_notified",
            entity_type="driver_reassignment",
            entity_id=context.workflow_id,
            data={
                "notification_type": "driver_reassignment",
                "executed_assignments": execution_result["executed_assignments"],
            },
            tenant_id=self.tenant_id,
            source="driver_reassignment_workflow",
        )
        
        return {"notifications_sent": True}


class DelayHandlingWorkflow:
    """Workflow for handling delivery delays."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
        self.optimization_engine = OptimizationEngine(tenant_id)
    
    def build(self) -> "WorkflowDefinition":
        """Build delay handling workflow."""
        
        return (WorkflowBuilder("delay_handling", self.tenant_id)
                .add_step(TaskStep("analyze_delay", self._analyze_delay))
                .add_step(TaskStep("assess_impact", self._assess_impact)
                         .depends_on("analyze_delay"))
                .add_step(ConditionStep("requires_reoptimization", self._requires_reoptimization)
                           .depends_on("assess_impact"))
                .add_step(TaskStep("optimize_recovery", self._optimize_recovery)
                         .depends_on("requires_reoptimization"))
                .add_step(ApprovalStep(
                    "approve_recovery_plan",
                    "delay_recovery_approval",
                    "Delay Recovery Plan Approval",
                    "Approve recovery plan for delayed assignment"
                ).depends_on("optimize_recovery"))
                .add_step(TaskStep("notify_customer", self._notify_customer)
                         .depends_on("assess_impact"))
                .add_step(TaskStep("update_assignment", self._update_assignment)
                         .depends_on("approve_recovery_plan"))
                .with_config(timeout_minutes=30)
                .build())
    
    async def _analyze_delay(self, context: WorkflowContext) -> Dict[str, Any]:
        """Analyze the delay details."""
        trigger_event = context.trigger_event
        assignment_id = trigger_event.get("entity_id")
        delay_data = trigger_event.get("data", {})
        
        return {
            "assignment_id": assignment_id,
            "delay_minutes": delay_data.get("delay_minutes", 0),
            "delay_reason": delay_data.get("reason", "unknown"),
            "impact_level": self._calculate_impact_level(delay_data.get("delay_minutes", 0)),
        }
    
    async def _assess_impact(self, context: WorkflowContext) -> Dict[str, Any]:
        """Assess the impact of the delay."""
        analysis_result = context.get_step_result("analyze_delay")
        
        # In a real system, this would check customer impact, SLA, etc.
        customer_impact = "high" if analysis_result["impact_level"] == "critical" else "medium"
        sla_risk = analysis_result["delay_minutes"] > 120  # 2 hours
        
        return {
            "customer_impact": customer_impact,
            "sla_risk": sla_risk,
            "requires_notification": True,
        }
    
    async def _requires_reoptimization(self, context: WorkflowContext) -> bool:
        """Determine if reoptimization is needed."""
        analysis_result = context.get_step_result("analyze_delay")
        impact_result = context.get_step_result("assess_impact")
        
        # Reoptimize if delay is significant or SLA at risk
        return (
            analysis_result["delay_minutes"] > 60 or
            impact_result["sla_risk"]
        )
    
    async def _optimize_recovery(self, context: WorkflowContext) -> Dict[str, Any]:
        """Optimize recovery plan."""
        analysis_result = context.get_step_result("analyze_delay")
        
        # Run optimization for delayed assignment
        optimization_result = await self.optimization_engine.optimize_load_assignment(
            load_id=analysis_result["assignment_id"],
            max_candidates=20
        )
        
        return {
            "recovery_options": optimization_result.recommendations,
            "best_option": optimization_result.recommendations[0] if optimization_result.recommendations else None,
        }
    
    async def _notify_customer(self, context: WorkflowContext) -> Dict[str, Any]:
        """Notify customer about delay."""
        analysis_result = context.get_step_result("analyze_delay")
        impact_result = context.get_step_result("assess_impact")
        
        await publish_event(
            event_type="customer_notified",
            entity_type="delay",
            entity_id=analysis_result["assignment_id"],
            data={
                "delay_minutes": analysis_result["delay_minutes"],
                "customer_impact": impact_result["customer_impact"],
                "notification_sent": True,
            },
            tenant_id=self.tenant_id,
            source="delay_handling_workflow",
        )
        
        return {"customer_notified": True}
    
    async def _update_assignment(self, context: WorkflowContext) -> Dict[str, Any]:
        """Update assignment with recovery plan."""
        recovery_result = context.get_step_result("optimize_recovery")
        
        # In a real system, this would update the Assignment record
        return {
            "assignment_updated": True,
            "recovery_plan": recovery_result["best_option"],
        }
    
    def _calculate_impact_level(self, delay_minutes: int) -> str:
        """Calculate impact level based on delay duration."""
        if delay_minutes >= 240:  # 4 hours
            return "critical"
        elif delay_minutes >= 120:  # 2 hours
            return "high"
        elif delay_minutes >= 60:  # 1 hour
            return "medium"
        else:
            return "low"
