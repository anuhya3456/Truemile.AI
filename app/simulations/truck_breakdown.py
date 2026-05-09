"""
Truck breakdown simulation script.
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


class TruckBreakdownSimulation:
    """Simulate truck breakdown scenarios."""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.logger = logger.bind(component="truck_breakdown_simulation")
    
    async def simulate_breakdown(
        self, 
        truck_id: str,
        breakdown_type: str = "mechanical",
        severity: str = "medium",
        location: Dict[str, Any] = None
    ):
        """Simulate a truck breakdown event."""
        
        if not location:
            # Generate random location near major cities
            locations = [
                {"city": "Chicago", "state": "IL", "lat": 41.8781, "lng": -87.6298},
                {"city": "Dallas", "state": "TX", "lat": 32.7767, "lng": -96.7970},
                {"city": "Denver", "state": "CO", "lat": 39.7392, "lng": -104.9903},
                {"city": "Atlanta", "state": "GA", "lat": 33.7490, "lng": -84.3880},
                {"city": "Phoenix", "state": "AZ", "lat": 33.4484, "lng": -112.0740},
            ]
            location = random.choice(locations)
        
        # Create breakdown event
        event_data = {
            "breakdown_type": breakdown_type,
            "severity": severity,
            "location": location,
            "truck_status": "breakdown",
            "estimated_downtime_hours": random.randint(2, 24),
            "requires_tow": random.choice([True, False]),
            "mechanic_dispatched": False,
            "parts_needed": random.choice([], ["alternator", "battery", "tires", "engine"]),
            "weather_conditions": random.choice(["clear", "rain", "snow", "fog"]),
            "road_conditions": random.choice(["dry", "wet", "icy", "construction"]),
            "traffic_impact": random.choice(["none", "minor", "major"]),
            "driver_safe": True,
            "fuel_level_percent": random.uniform(10, 80),
            "mileage_at_breakdown": random.randint(50000, 150000),
        }
        
        event = EventCreate(
            event_id=f"breakdown_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.TRUCK_BREAKDOWN,
            source="simulation",
            entity_type="truck",
            entity_id=truck_id,
            event_data=event_data,
            correlation_id=str(uuid4()),
        )
        
        # Publish event
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Truck breakdown simulated",
            truck_id=truck_id,
            breakdown_type=breakdown_type,
            severity=severity,
            location=location,
            event_id=event.event_id,
        )
        
        return event
    
    async def simulate_breakdown_recovery_workflow(
        self,
        truck_id: str,
        breakdown_event_id: str
    ):
        """Simulate the complete breakdown recovery workflow."""
        
        self.logger.info(
            "Starting breakdown recovery workflow simulation",
            truck_id=truck_id,
            breakdown_event_id=breakdown_event_id,
        )
        
        # Step 1: Mechanic dispatch
        await asyncio.sleep(2)
        await self._dispatch_mechanic(truck_id, breakdown_event_id)
        
        # Step 2: Driver reassignment if needed
        await asyncio.sleep(3)
        await self._handle_driver_reassignment(truck_id, breakdown_event_id)
        
        # Step 3: Load recovery
        await asyncio.sleep(2)
        await self._handle_load_recovery(truck_id, breakdown_event_id)
        
        # Step 4: Schedule repair
        await asyncio.sleep(1)
        await self._schedule_repair(truck_id, breakdown_event_id)
        
        # Step 5: Update fleet status
        await asyncio.sleep(1)
        await self._update_fleet_status(truck_id, breakdown_event_id)
        
        self.logger.info(
            "Breakdown recovery workflow simulation completed",
            truck_id=truck_id,
            breakdown_event_id=breakdown_event_id,
        )
    
    async def _dispatch_mechanic(self, truck_id: str, breakdown_event_id: str):
        """Simulate mechanic dispatch."""
        
        dispatch_data = {
            "mechanic_id": f"MECH_{random.randint(100, 999)}",
            "mechanic_name": f"Mechanic {random.randint(1, 10)}",
            "eta_minutes": random.randint(30, 120),
            "equipment_needed": random.choice(["basic", "heavy", "specialized"]),
            "dispatch_time": datetime.utcnow().isoformat(),
        }
        
        event = EventCreate(
            event_id=f"mechanic_dispatch_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.MAINTENANCE_DUE,
            source="simulation",
            entity_type="truck",
            entity_id=truck_id,
            event_data=dispatch_data,
            correlation_id=breakdown_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Mechanic dispatched",
            truck_id=truck_id,
            mechanic_id=dispatch_data["mechanic_id"],
            eta_minutes=dispatch_data["eta_minutes"],
        )
    
    async def _handle_driver_reassignment(self, truck_id: str, breakdown_event_id: str):
        """Simulate driver reassignment process."""
        
        # Check if driver needs reassignment
        needs_reassignment = random.choice([True, False])
        
        if needs_reassignment:
            reassignment_data = {
                "driver_id": f"DRV_{random.randint(100, 999)}",
                "current_assignment_id": f"assignment_{random.randint(1000, 9999)}",
                "reassignment_reason": "truck_breakdown",
                "new_truck_id": f"TRK_{random.randint(100, 999)}",
                "estimated_delay_hours": random.randint(1, 6),
                "customer_notification_sent": True,
            }
            
            event = EventCreate(
                event_id=f"driver_reassignment_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.DRIVER_UNAVAILABLE,
                source="simulation",
                entity_type="driver",
                entity_id=reassignment_data["driver_id"],
                event_data=reassignment_data,
                correlation_id=breakdown_event_id,
            )
            
            await self.event_bus.publish(event.dict())
            
            self.logger.info(
                "Driver reassigned due to breakdown",
                truck_id=truck_id,
                driver_id=reassignment_data["driver_id"],
                new_truck_id=reassignment_data["new_truck_id"],
            )
    
    async def _handle_load_recovery(self, truck_id: str, breakdown_event_id: str):
        """Simulate load recovery operations."""
        
        load_recovery_data = {
            "affected_loads": random.randint(1, 3),
            "load_ids": [f"LD{random.randint(10000, 99999):06d}" for _ in range(random.randint(1, 3))],
            "recovery_method": random.choice(["transfer", "delay", "reroute"]),
            "estimated_delay_hours": random.randint(2, 12),
            "additional_cost": random.uniform(100, 1000),
            "customer_notified": True,
            "alternative_arranged": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"load_recovery_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DELAY_DETECTED,
            source="simulation",
            entity_type="load",
            entity_id=load_recovery_data["load_ids"][0] if load_recovery_data["load_ids"] else "unknown",
            event_data=load_recovery_data,
            correlation_id=breakdown_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Load recovery initiated",
            truck_id=truck_id,
            affected_loads=load_recovery_data["affected_loads"],
            recovery_method=load_recovery_data["recovery_method"],
        )
    
    async def _schedule_repair(self, truck_id: str, breakdown_event_id: str):
        """Simulate repair scheduling."""
        
        repair_data = {
            "repair_shop_id": f"SHOP_{random.randint(100, 999)}",
            "repair_shop_name": f"Repair Shop {random.randint(1, 20)}",
            "estimated_repair_hours": random.randint(4, 48),
            "estimated_cost": random.uniform(500, 5000),
            "parts_ordered": random.choice([], ["alternator", "battery", "tires"]),
            "repair_priority": random.choice(["low", "medium", "high", "critical"]),
            "warranty_coverage": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"repair_schedule_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.MAINTENANCE_DUE,
            source="simulation",
            entity_type="truck",
            entity_id=truck_id,
            event_data=repair_data,
            correlation_id=breakdown_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Repair scheduled",
            truck_id=truck_id,
            repair_shop=repair_data["repair_shop_name"],
            estimated_hours=repair_data["estimated_repair_hours"],
        )
    
    async def _update_fleet_status(self, truck_id: str, breakdown_event_id: str):
        """Simulate fleet status update."""
        
        status_data = {
            "truck_id": truck_id,
            "new_status": "breakdown",
            "availability_impact": "unavailable",
            "fleet_utilization_change": -random.uniform(0.5, 2.0),
            "revenue_impact_daily": -random.uniform(500, 2000),
            "backup_truck_available": random.choice([True, False]),
            "schedule_rebalancing_required": True,
        }
        
        event = EventCreate(
            event_id=f"fleet_status_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.OPTIMIZATION_REQUESTED,
            source="simulation",
            entity_type="fleet",
            entity_id="default",  # Would be actual fleet ID
            event_data=status_data,
            correlation_id=breakdown_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Fleet status updated",
            truck_id=truck_id,
            new_status=status_data["new_status"],
            utilization_change=status_data["fleet_utilization_change"],
        )


async def run_truck_breakdown_simulation():
    """Run the truck breakdown simulation."""
    
    simulator = TruckBreakdownSimulation()
    
    # Simulate multiple breakdown scenarios
    scenarios = [
        {
            "truck_id": "TRK001",
            "breakdown_type": "engine_failure",
            "severity": "critical",
            "location": {"city": "Chicago", "state": "IL", "lat": 41.8781, "lng": -87.6298}
        },
        {
            "truck_id": "TRK002", 
            "breakdown_type": "tire_blowout",
            "severity": "medium",
            "location": {"city": "Dallas", "state": "TX", "lat": 32.7767, "lng": -96.7970}
        },
        {
            "truck_id": "TRK003",
            "breakdown_type": "transmission_issue",
            "severity": "high",
            "location": {"city": "Denver", "state": "CO", "lat": 39.7392, "lng": -104.9903}
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{'='*60}")
        print(f"Simulating {scenario['breakdown_type']} for truck {scenario['truck_id']}")
        print(f"{'='*60}")
        
        # Simulate breakdown
        event = await simulator.simulate_breakdown(
            truck_id=scenario["truck_id"],
            breakdown_type=scenario["breakdown_type"],
            severity=scenario["severity"],
            location=scenario["location"]
        )
        
        # Simulate recovery workflow
        await simulator.simulate_breakdown_recovery_workflow(
            truck_id=scenario["truck_id"],
            breakdown_event_id=event.event_id
        )
        
        # Wait between scenarios
        await asyncio.sleep(2)
    
    print(f"\n{'='*60}")
    print("Truck breakdown simulation completed!")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(run_truck_breakdown_simulation())
