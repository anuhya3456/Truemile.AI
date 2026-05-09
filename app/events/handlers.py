"""
Event handlers for different event types.
"""
from typing import Dict, Any
from datetime import datetime, timedelta

from .event_bus import EventHandler, EventMessage
from app.infrastructure.logging import get_logger
from app.models import EventType

logger = get_logger()


class TruckBreakdownHandler(EventHandler):
    """Handler for truck breakdown events."""
    
    def can_handle(self, event_type: str) -> bool:
        return event_type == EventType.TRUCK_BREAKDOWN.value
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle truck breakdown event."""
        try:
            self.logger.info(
                "Handling truck breakdown",
                event_id=event.event_id,
                entity_id=event.entity_id,
            )
            
            # Extract breakdown data
            truck_id = event.entity_id
            breakdown_data = event.data
            
            # Update truck status in database
            await self._update_truck_status(truck_id, "breakdown")
            
            # Create maintenance event
            await self._create_maintenance_event(truck_id, breakdown_data)
            
            # Trigger breakdown recovery workflow
            await self._trigger_breakdown_workflow(event)
            
            # Notify dispatch
            await self._notify_dispatch(truck_id, breakdown_data)
            
            self.logger.info(
                "Truck breakdown handled successfully",
                truck_id=truck_id,
            )
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to handle truck breakdown",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _update_truck_status(self, truck_id: str, status: str) -> None:
        """Update truck status in database."""
        from app.infrastructure.database import AsyncSessionFactory
        from app.models import Truck, TruckStatus
        
        async with AsyncSessionFactory() as session:
            truck = await session.get(Truck, truck_id)
            if truck:
                truck.status = TruckStatus(status)
                truck.updated_at = datetime.utcnow()
                await session.commit()
    
    async def _create_maintenance_event(self, truck_id: str, breakdown_data: Dict[str, Any]) -> None:
        """Create maintenance event for the breakdown."""
        from app.infrastructure.database import AsyncSessionFactory
        from app.models import MaintenanceEvent
        
        async with AsyncSessionFactory() as session:
            maintenance_event = MaintenanceEvent(
                truck_id=truck_id,
                event_type="breakdown",
                description=breakdown_data.get("description", "Truck breakdown"),
                priority=breakdown_data.get("priority", "high"),
                status="pending",
                reported_at=datetime.utcnow(),
                location=breakdown_data.get("location"),
                latitude=breakdown_data.get("latitude"),
                longitude=breakdown_data.get("longitude"),
                tenant_id=self.tenant_id,
            )
            
            session.add(maintenance_event)
            await session.commit()
    
    async def _trigger_breakdown_workflow(self, event: EventMessage) -> None:
        """Trigger breakdown recovery workflow."""
        from .event_bus import publish_event
        
        await publish_event(
            event_type="workflow_triggered",
            entity_type="workflow",
            entity_id=f"breakdown_recovery_{event.entity_id}",
            data={
                "workflow_type": "truck_breakdown_recovery",
                "trigger_event": event.to_dict(),
                "truck_id": event.entity_id,
            },
            tenant_id=self.tenant_id,
            source="truck_breakdown_handler",
        )
    
    async def _notify_dispatch(self, truck_id: str, breakdown_data: Dict[str, Any]) -> None:
        """Notify dispatch about breakdown."""
        # In a real system, this would send notifications via email, SMS, etc.
        self.logger.info(
            "Dispatch notification sent",
            truck_id=truck_id,
            breakdown_location=breakdown_data.get("location"),
        )


class DriverUnavailableHandler(EventHandler):
    """Handler for driver unavailable events."""
    
    def can_handle(self, event_type: str) -> bool:
        return event_type == EventType.DRIVER_UNAVAILABLE.value
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle driver unavailable event."""
        try:
            self.logger.info(
                "Handling driver unavailable",
                event_id=event.event_id,
                entity_id=event.entity_id,
            )
            
            driver_id = event.entity_id
            unavailability_data = event.data
            
            # Update driver status
            await self._update_driver_status(driver_id, unavailability_data)
            
            # Check for active assignments
            active_assignments = await self._get_active_assignments(driver_id)
            
            if active_assignments:
                # Trigger reassignment workflow
                await self._trigger_reassignment_workflow(driver_id, active_assignments, event)
            
            self.logger.info(
                "Driver unavailable handled successfully",
                driver_id=driver_id,
            )
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to handle driver unavailable",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _update_driver_status(self, driver_id: str, data: Dict[str, Any]) -> None:
        """Update driver status and availability."""
        from app.infrastructure.database import AsyncSessionFactory
        from app.models import Driver, DriverStatus
        
        async with AsyncSessionFactory() as session:
            driver = await session.get(Driver, driver_id)
            if driver:
                driver.status = DriverStatus(data.get("status", "sick"))
                driver.next_available_time = data.get("available_until")
                driver.updated_at = datetime.utcnow()
                await session.commit()
    
    async def _get_active_assignments(self, driver_id: str) -> list:
        """Get active assignments for the driver."""
        from app.infrastructure.database import AsyncSessionFactory
        from app.models import Assignment, AssignmentStatus
        
        async with AsyncSessionFactory() as session:
            from sqlalchemy import select
            
            stmt = select(Assignment).where(
                Assignment.driver_id == driver_id,
                Assignment.status.in_([AssignmentStatus.ACTIVE, AssignmentStatus.APPROVED])
            )
            result = await session.execute(stmt)
            return result.scalars().all()
    
    async def _trigger_reassignment_workflow(self, driver_id: str, assignments: list, trigger_event: EventMessage) -> None:
        """Trigger driver reassignment workflow."""
        from .event_bus import publish_event
        
        assignment_ids = [str(assignment.id) for assignment in assignments]
        
        await publish_event(
            event_type="workflow_triggered",
            entity_type="workflow",
            entity_id=f"driver_reassignment_{driver_id}",
            data={
                "workflow_type": "driver_reassignment",
                "trigger_event": trigger_event.to_dict(),
                "driver_id": driver_id,
                "affected_assignments": assignment_ids,
            },
            tenant_id=self.tenant_id,
            source="driver_unavailable_handler",
        )


class LoadCreatedHandler(EventHandler):
    """Handler for load created events."""
    
    def can_handle(self, event_type: str) -> bool:
        return event_type == EventType.LOAD_CREATED.value
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle load created event."""
        try:
            self.logger.info(
                "Handling load created",
                event_id=event.event_id,
                entity_id=event.entity_id,
            )
            
            load_id = event.entity_id
            load_data = event.data
            
            # Trigger optimization for new load
            await self._trigger_optimization(load_id, load_data, event)
            
            # Check for urgent loads
            if load_data.get("priority") in ["urgent", "critical"]:
                await self._handle_urgent_load(load_id, load_data)
            
            self.logger.info(
                "Load created handled successfully",
                load_id=load_id,
            )
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to handle load created",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _trigger_optimization(self, load_id: str, load_data: Dict[str, Any], trigger_event: EventMessage) -> None:
        """Trigger optimization for the new load."""
        from .event_bus import publish_event
        
        await publish_event(
            event_type="optimization_requested",
            entity_type="load",
            entity_id=load_id,
            data={
                "optimization_type": "load_assignment",
                "load_data": load_data,
                "trigger_event": trigger_event.to_dict(),
                "priority": load_data.get("priority", "normal"),
            },
            tenant_id=self.tenant_id,
            source="load_created_handler",
        )
    
    async def _handle_urgent_load(self, load_id: str, load_data: Dict[str, Any]) -> None:
        """Handle urgent load with immediate processing."""
        self.logger.warning(
            "Urgent load detected - immediate processing required",
            load_id=load_id,
            priority=load_data.get("priority"),
        )
        
        # In a real system, this might trigger immediate notifications
        # or special handling workflows


class DelayDetectedHandler(EventHandler):
    """Handler for delay detected events."""
    
    def can_handle(self, event_type: str) -> bool:
        return event_type == EventType.DELAY_DETECTED.value
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle delay detected event."""
        try:
            self.logger.info(
                "Handling delay detected",
                event_id=event.event_id,
                entity_id=event.entity_id,
            )
            
            assignment_id = event.entity_id
            delay_data = event.data
            
            # Update assignment with delay information
            await self._update_assignment_delay(assignment_id, delay_data)
            
            # Check if re-optimization is needed
            if delay_data.get("delay_minutes", 0) > 60:  # 1 hour threshold
                await self._trigger_reoptimization(assignment_id, delay_data, event)
            
            # Notify stakeholders
            await self._notify_delay_stakeholders(assignment_id, delay_data)
            
            self.logger.info(
                "Delay detected handled successfully",
                assignment_id=assignment_id,
            )
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to handle delay detected",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _update_assignment_delay(self, assignment_id: str, delay_data: Dict[str, Any]) -> None:
        """Update assignment with delay information."""
        from app.infrastructure.database import AsyncSessionFactory
        from app.models import Assignment
        
        async with AsyncSessionFactory() as session:
            assignment = await session.get(Assignment, assignment_id)
            if assignment:
                assignment.delay_minutes = delay_data.get("delay_minutes", 0)
                assignment.updated_at = datetime.utcnow()
                await session.commit()
    
    async def _trigger_reoptimization(self, assignment_id: str, delay_data: Dict[str, Any], trigger_event: EventMessage) -> None:
        """Trigger re-optimization due to delay."""
        from .event_bus import publish_event
        
        await publish_event(
            event_type="optimization_requested",
            entity_type="assignment",
            entity_id=assignment_id,
            data={
                "optimization_type": "delay_recovery",
                "delay_data": delay_data,
                "trigger_event": trigger_event.to_dict(),
                "priority": "high",
            },
            tenant_id=self.tenant_id,
            source="delay_detected_handler",
        )
    
    async def _notify_delay_stakeholders(self, assignment_id: str, delay_data: Dict[str, Any]) -> None:
        """Notify stakeholders about the delay."""
        self.logger.info(
            "Delay notifications sent",
            assignment_id=assignment_id,
            delay_minutes=delay_data.get("delay_minutes"),
        )


class OptimizationRequestedHandler(EventHandler):
    """Handler for optimization requested events."""
    
    def can_handle(self, event_type: str) -> bool:
        return event_type == EventType.OPTIMIZATION_REQUESTED.value
    
    async def handle(self, event: EventMessage) -> bool:
        """Handle optimization requested event."""
        try:
            self.logger.info(
                "Handling optimization requested",
                event_id=event.event_id,
                entity_id=event.entity_id,
            )
            
            optimization_data = event.data
            optimization_type = optimization_data.get("optimization_type")
            
            # Queue optimization task
            await self._queue_optimization_task(event)
            
            self.logger.info(
                "Optimization requested handled successfully",
                optimization_type=optimization_type,
            )
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to handle optimization requested",
                event_id=event.event_id,
                error=str(e),
            )
            return False
    
    async def _queue_optimization_task(self, event: EventMessage) -> None:
        """Queue optimization task for background processing."""
        from workers.celery_app import optimization_task
        
        # Queue the optimization task
        optimization_task.delay(
            tenant_id=self.tenant_id,
            event_data=event.to_dict(),
        )
