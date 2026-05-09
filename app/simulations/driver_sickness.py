"""
Driver sickness/unavailability simulation script.
"""
import asyncio
import random
from datetime import datetime, timedelta
from uuid import uuid4
from typing import Dict, Any

from events.event_bus import EventBus
from api.v1.schemas import EventType, EventCreate
from app.infrastructure.logging import get_logger

logger = get_logger()


class DriverSicknessSimulation:
    """Simulate driver sickness scenarios."""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.logger = logger.bind(component="driver_sickness_simulation")
    
    async def simulate_driver_sickness(
        self,
        driver_id: str,
        sickness_type: str = "illness",
        severity: str = "medium",
        expected_duration_hours: int = None
    ):
        """Simulate driver sickness event."""
        
        if not expected_duration_hours:
            expected_duration_hours = random.randint(8, 72)
        
        # Create sickness event
        event_data = {
            "sickness_type": sickness_type,
            "severity": severity,
            "expected_duration_hours": expected_duration_hours,
            "reported_at": datetime.utcnow().isoformat(),
            "symptoms": random.choice([
                ["fever", "fatigue"],
                ["headache", "nausea"],
                ["injury", "pain"],
                ["exhaustion", "stress"]
            ]),
            "medical_attention_required": random.choice([True, False]),
            "doctor_note_required": random.choice([True, False]),
            "contagious": random.choice([True, False]),
            "current_location": {
                "city": random.choice(["Chicago", "Dallas", "Atlanta", "Phoenix"]),
                "state": random.choice(["IL", "TX", "GA", "AZ"]),
                "facility": random.choice(["truck_stop", "hospital", "hotel", "home"])
            },
            "return_to_work_date": (datetime.utcnow() + timedelta(hours=expected_duration_hours)).isoformat(),
            "emergency_contact_notified": True,
            "insurance_claim_filed": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"driver_sickness_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DRIVER_UNAVAILABLE,
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=event_data,
            correlation_id=str(uuid4()),
        )
        
        # Publish event
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Driver sickness simulated",
            driver_id=driver_id,
            sickness_type=sickness_type,
            severity=severity,
            expected_duration_hours=expected_duration_hours,
            event_id=event.event_id,
        )
        
        return event
    
    async def simulate_driver_recovery_workflow(
        self,
        driver_id: str,
        sickness_event_id: str
    ):
        """Simulate complete driver recovery workflow."""
        
        self.logger.info(
            "Starting driver recovery workflow simulation",
            driver_id=driver_id,
            sickness_event_id=sickness_event_id,
        )
        
        # Step 1: Check current assignments
        await asyncio.sleep(1)
        await self._check_current_assignments(driver_id, sickness_event_id)
        
        # Step 2: Find replacement driver
        await asyncio.sleep(2)
        await self._find_replacement_driver(driver_id, sickness_event_id)
        
        # Step 3: Handle load reassignment
        await asyncio.sleep(2)
        await self._handle_load_reassignment(driver_id, sickness_event_id)
        
        # Step 4: Update driver status
        await asyncio.sleep(1)
        await self._update_driver_status(driver_id, sickness_event_id)
        
        # Step 5: Notify stakeholders
        await asyncio.sleep(1)
        await self._notify_stakeholders(driver_id, sickness_event_id)
        
        # Step 6: Update fleet schedule
        await asyncio.sleep(1)
        await self._update_fleet_schedule(driver_id, sickness_event_id)
        
        self.logger.info(
            "Driver recovery workflow simulation completed",
            driver_id=driver_id,
            sickness_event_id=sickness_event_id,
        )
    
    async def _check_current_assignments(self, driver_id: str, sickness_event_id: str):
        """Check driver's current assignments."""
        
        assignment_data = {
            "driver_id": driver_id,
            "active_assignments": random.randint(0, 2),
            "assignment_ids": [f"assignment_{random.randint(1000, 9999)}" for _ in range(random.randint(0, 2))],
            "loads_affected": random.randint(0, 2),
            "estimated_impact_hours": random.randint(0, 48),
            "revenue_at_risk": random.uniform(0, 3000),
            "customers_affected": random.randint(0, 2),
            "immediate_action_required": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"assignment_check_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DELAY_DETECTED,
            source="simulation",
            entity_type="assignment",
            entity_id=assignment_data["assignment_ids"][0] if assignment_data["assignment_ids"] else "none",
            event_data=assignment_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Current assignments checked",
            driver_id=driver_id,
            active_assignments=assignment_data["active_assignments"],
            loads_affected=assignment_data["loads_affected"],
        )
    
    async def _find_replacement_driver(self, driver_id: str, sickness_event_id: str):
        """Find replacement driver for affected assignments."""
        
        replacement_data = {
            "original_driver_id": driver_id,
            "replacement_driver_id": f"DRV_{random.randint(100, 999)}",
            "replacement_driver_name": f"Driver {random.randint(1, 50)}",
            "replacement_driver_experience_years": random.randint(2, 15),
            "replacement_driver_hos_available": random.uniform(4, 11),
            "replacement_driver_location": {
                "city": random.choice(["Chicago", "Dallas", "Atlanta"]),
                "state": random.choice(["IL", "TX", "GA"]),
                "distance_to_load_miles": random.randint(10, 200)
            },
            "replacement_cost_per_hour": random.uniform(25, 45),
            "replacement_available_immediately": random.choice([True, False]),
            "replacement_equipment_compatible": True,
            "search_time_minutes": random.randint(5, 30),
        }
        
        event = EventCreate(
            event_id=f"replacement_found_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DRIVER_UNAVAILABLE,
            source="simulation",
            entity_type="driver",
            entity_id=replacement_data["replacement_driver_id"],
            event_data=replacement_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Replacement driver found",
            original_driver_id=driver_id,
            replacement_driver_id=replacement_data["replacement_driver_id"],
            search_time_minutes=replacement_data["search_time_minutes"],
        )
    
    async def _handle_load_reassignment(self, driver_id: str, sickness_event_id: str):
        """Handle load reassignment due to driver sickness."""
        
        reassignment_data = {
            "original_driver_id": driver_id,
            "reassignment_type": random.choice(["transfer", "delay", "cancel"]),
            "loads_reassigned": random.randint(0, 2),
            "load_ids": [f"LD{random.randint(10000, 99999):06d}" for _ in range(random.randint(0, 2))],
            "additional_cost": random.uniform(0, 1500),
            "delay_impact_hours": random.randint(0, 24),
            "customer_notified": True,
            "customer_approval_required": random.choice([True, False]),
            "penalty_risk": random.choice([True, False]),
            "alternative_transportation_arranged": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"load_reassignment_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DELAY_DETECTED,
            source="simulation",
            entity_type="load",
            entity_id=reassignment_data["load_ids"][0] if reassignment_data["load_ids"] else "none",
            event_data=reassignment_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Load reassignment handled",
            driver_id=driver_id,
            loads_reassigned=reassignment_data["loads_reassigned"],
            reassignment_type=reassignment_data["reassignment_type"],
        )
    
    async def _update_driver_status(self, driver_id: str, sickness_event_id: str):
        """Update driver status in the system."""
        
        status_data = {
            "driver_id": driver_id,
            "previous_status": "available",
            "new_status": "sick",
            "status_change_reason": "sickness_reported",
            "status_change_time": datetime.utcnow().isoformat(),
            "expected_return_date": (datetime.utcnow() + timedelta(hours=random.randint(8, 72))).isoformat(),
            "hos_hours_remaining": random.uniform(0, 11),
            "current_location_updated": True,
            "emergency_contact_updated": True,
            "insurance_claim_status": random.choice(["filed", "pending", "approved"]),
            "doctor_note_received": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"driver_status_update_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DRIVER_UNAVAILABLE,
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=status_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Driver status updated",
            driver_id=driver_id,
            new_status=status_data["new_status"],
            expected_return_date=status_data["expected_return_date"],
        )
    
    async def _notify_stakeholders(self, driver_id: str, sickness_event_id: str):
        """Notify all relevant stakeholders."""
        
        notification_data = {
            "driver_id": driver_id,
            "notifications_sent": [
                {
                    "recipient_type": "dispatcher",
                    "recipient_id": f"DISP_{random.randint(1, 10)}",
                    "notification_method": "email",
                    "sent_at": datetime.utcnow().isoformat(),
                    "acknowledged": True,
                },
                {
                    "recipient_type": "safety_manager",
                    "recipient_id": f"SAFE_{random.randint(1, 5)}",
                    "notification_method": "sms",
                    "sent_at": datetime.utcnow().isoformat(),
                    "acknowledged": True,
                },
                {
                    "recipient_type": "customer",
                    "recipient_id": f"CUST_{random.randint(100, 999)}",
                    "notification_method": "phone",
                    "sent_at": datetime.utcnow().isoformat(),
                    "acknowledged": random.choice([True, False]),
                }
            ],
            "escalation_triggered": random.choice([True, False]),
            "compliance_report_generated": True,
            "documentation_updated": True,
        }
        
        event = EventCreate(
            event_id=f"stakeholder_notification_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.APPROVAL_RECEIVED,  # Using this as a general notification event
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=notification_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Stakeholders notified",
            driver_id=driver_id,
            notifications_sent=len(notification_data["notifications_sent"]),
            escalation_triggered=notification_data["escalation_triggered"],
        )
    
    async def _update_fleet_schedule(self, driver_id: str, sickness_event_id: str):
        """Update fleet schedule to account for driver absence."""
        
        schedule_data = {
            "driver_id": driver_id,
            "schedule_impact": {
                "assignments_cancelled": random.randint(0, 2),
                "assignments_delayed": random.randint(0, 2),
                "assignments_transferred": random.randint(0, 2),
                "total_hours_affected": random.randint(0, 48),
                "revenue_impact": random.uniform(0, 3000),
            },
            "fleet_utilization_change": -random.uniform(0.5, 3.0),
            "backup_resources_deployed": random.choice([True, False]),
            "schedule_reoptimized": True,
            "new_assignments_created": random.randint(0, 2),
            "customer_commitments_updated": True,
        }
        
        event = EventCreate(
            event_id=f"schedule_update_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.OPTIMIZATION_REQUESTED,
            source="simulation",
            entity_type="fleet",
            entity_id="default",  # Would be actual fleet ID
            event_data=schedule_data,
            correlation_id=sickness_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Fleet schedule updated",
            driver_id=driver_id,
            utilization_change=schedule_data["fleet_utilization_change"],
            assignments_affected=schedule_data["schedule_impact"]["total_hours_affected"],
        )


async def run_driver_sickness_simulation():
    """Run driver sickness simulation."""
    
    simulator = DriverSicknessSimulation()
    
    # Simulate multiple sickness scenarios
    scenarios = [
        {
            "driver_id": "DRV001",
            "sickness_type": "flu",
            "severity": "high",
            "expected_duration_hours": 48
        },
        {
            "driver_id": "DRV002",
            "sickness_type": "injury",
            "severity": "critical",
            "expected_duration_hours": 72
        },
        {
            "driver_id": "DRV003",
            "sickness_type": "exhaustion",
            "severity": "medium",
            "expected_duration_hours": 24
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{'='*60}")
        print(f"Simulating {scenario['sickness_type']} for driver {scenario['driver_id']}")
        print(f"{'='*60}")
        
        # Simulate sickness
        event = await simulator.simulate_driver_sickness(
            driver_id=scenario["driver_id"],
            sickness_type=scenario["sickness_type"],
            severity=scenario["severity"],
            expected_duration_hours=scenario["expected_duration_hours"]
        )
        
        # Simulate recovery workflow
        await simulator.simulate_driver_recovery_workflow(
            driver_id=scenario["driver_id"],
            sickness_event_id=event.event_id
        )
        
        # Wait between scenarios
        await asyncio.sleep(2)
    
    print(f"\n{'='*60}")
    print("Driver sickness simulation completed!")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(run_driver_sickness_simulation())
