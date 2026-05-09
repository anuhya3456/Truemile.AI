"""
HOS (Hours of Service) violation simulation script.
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


class HOSViolationSimulation:
    """Simulate HOS violation scenarios."""
    
    def __init__(self):
        self.event_bus = EventBus()
        self.logger = logger.bind(component="hos_violation_simulation")
    
    async def simulate_hos_violation(
        self,
        driver_id: str,
        violation_type: str = "driving_hours",
        severity: str = "medium",
        current_hours: float = None
    ):
        """Simulate an HOS violation event."""
        
        if not current_hours:
            current_hours = random.uniform(8.5, 12.0)
        
        # Create HOS violation event
        event_data = {
            "violation_type": violation_type,
            "severity": severity,
            "current_driving_hours": current_hours,
            "current_on_duty_hours": current_hours + random.uniform(1, 3),
            "driving_hours_today": current_hours,
            "on_duty_hours_today": current_hours + random.uniform(1, 3),
            "driving_hours_week": random.uniform(55, 70),
            "last_cycle_reset": (datetime.utcnow() - timedelta(days=random.randint(1, 7))).isoformat(),
            "violation_detected_at": datetime.utcnow().isoformat(),
            "violation_threshold": {
                "max_driving_hours_daily": 11.0,
                "max_on_duty_hours_daily": 14.0,
                "max_driving_hours_weekly": 60.0,
                "required_break_minutes": 30,
            },
            "excess_hours": max(0, current_hours - 11.0),
            "time_until_reset": random.uniform(2, 8),
            "current_location": {
                "city": random.choice(["Chicago", "Dallas", "Atlanta", "Phoenix"]),
                "state": random.choice(["IL", "TX", "GA", "AZ"]),
                "nearest_truck_stop": f"Truck Stop {random.randint(1, 50)}",
                "distance_to_rest_miles": random.randint(5, 50),
            },
            "load_status": random.choice(["in_transit", "loading", "unloading", "between_loads"]),
            "load_id": f"LD{random.randint(10000, 99999):06d}" if random.random() > 0.3 else None,
            "emergency_exception": False,
            "adverse_conditions": random.choice([True, False]),
            "short_haul_exception": random.choice([True, False]),
        }
        
        event = EventCreate(
            event_id=f"hos_violation_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.HOS_VIOLATION_RISK,
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=event_data,
            correlation_id=str(uuid4()),
        )
        
        # Publish event
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "HOS violation simulated",
            driver_id=driver_id,
            violation_type=violation_type,
            severity=severity,
            current_hours=current_hours,
            event_id=event.event_id,
        )
        
        return event
    
    async def simulate_hos_compliance_workflow(
        self,
        driver_id: str,
        violation_event_id: str
    ):
        """Simulate complete HOS compliance workflow."""
        
        self.logger.info(
            "Starting HOS compliance workflow simulation",
            driver_id=driver_id,
            violation_event_id=violation_event_id,
        )
        
        # Step 1: Immediate safety actions
        await asyncio.sleep(1)
        await self._immediate_safety_actions(driver_id, violation_event_id)
        
        # Step 2: Driver communication
        await asyncio.sleep(2)
        await self._communicate_with_driver(driver_id, violation_event_id)
        
        # Step 3: Load management
        await asyncio.sleep(2)
        await self._manage_affected_loads(driver_id, violation_event_id)
        
        # Step 4: Schedule adjustments
        await asyncio.sleep(2)
        await self._adjust_driver_schedule(driver_id, violation_event_id)
        
        # Step 5: Compliance reporting
        await asyncio.sleep(1)
        await self._generate_compliance_reports(driver_id, violation_event_id)
        
        # Step 6: Preventive measures
        await asyncio.sleep(1)
        await self._implement_preventive_measures(driver_id, violation_event_id)
        
        self.logger.info(
            "HOS compliance workflow simulation completed",
            driver_id=driver_id,
            violation_event_id=violation_event_id,
        )
    
    async def _immediate_safety_actions(self, driver_id: str, violation_event_id: str):
        """Take immediate safety actions for HOS violation."""
        
        safety_data = {
            "driver_id": driver_id,
            "immediate_actions": [
                {
                    "action": "driver_notification_sent",
                    "timestamp": datetime.utcnow().isoformat(),
                    "method": "electronic_log_alert",
                    "message": "HOS violation detected - please find safe location to rest",
                    "acknowledged": random.choice([True, False]),
                },
                {
                    "action": "dispatcher_alerted",
                    "timestamp": datetime.utcnow().isoformat(),
                    "dispatcher_id": f"DISP_{random.randint(1, 10)}",
                    "alert_type": "hos_violation",
                    "priority": "high",
                },
                {
                    "action": "safety_manager_notified",
                    "timestamp": datetime.utcnow().isoformat(),
                    "manager_id": f"SAFE_{random.randint(1, 5)}",
                    "escalation_level": random.choice(["standard", "urgent"]),
                }
            ],
            "risk_assessment": {
                "fatigue_risk": random.choice(["low", "medium", "high"]),
                "accident_risk": random.choice(["low", "medium", "high"]),
                "compliance_risk": "high",
                "immediate_danger": random.choice([True, False]),
            },
            "location_analysis": {
                "safe_parking_available": random.choice([True, False]),
                "nearest_rest_area_miles": random.randint(1, 30),
                "weather_conditions": random.choice(["clear", "rain", "snow", "fog"]),
                "road_conditions": random.choice(["dry", "wet", "icy"]),
            }
        }
        
        event = EventCreate(
            event_id=f"safety_actions_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.HOS_VIOLATION_RISK,
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=safety_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Immediate safety actions taken",
            driver_id=driver_id,
            actions_taken=len(safety_data["immediate_actions"]),
            fatigue_risk=safety_data["risk_assessment"]["fatigue_risk"],
        )
    
    async def _communicate_with_driver(self, driver_id: str, violation_event_id: str):
        """Communicate with driver about HOS violation."""
        
        communication_data = {
            "driver_id": driver_id,
            "communications": [
                {
                    "type": "eld_alert",
                    "timestamp": datetime.utcnow().isoformat(),
                    "message": "HOS violation: You have exceeded legal driving hours",
                    "response_required": True,
                    "driver_response": random.choice(["acknowledged", "disputed", "emergency"]),
                    "response_time_minutes": random.randint(1, 15),
                },
                {
                    "type": "phone_call",
                    "timestamp": (datetime.utcnow() + timedelta(minutes=5)).isoformat(),
                    "initiated_by": f"DISP_{random.randint(1, 10)}",
                    "duration_minutes": random.randint(3, 15),
                    "outcome": random.choice(["driver_cooperative", "driver_resistant", "emergency_reported"]),
                },
                {
                    "type": "follow_up_text",
                    "timestamp": (datetime.utcnow() + timedelta(minutes=20)).isoformat(),
                    "message": "Please confirm your location and rest plans",
                    "delivered": True,
                    "read": random.choice([True, False]),
                }
            ],
            "driver_status": {
                "current_condition": random.choice(["fatigued", "alert", "stressed"]),
                "medical_attention_needed": random.choice([True, False]),
                "willing_to_comply": random.choice([True, False]),
                "emergency_declared": random.choice([True, False]),
            },
            "next_steps": {
                "immediate_rest_required": True,
                "rest_location_identified": random.choice([True, False]),
                "load_rearrangement_needed": random.choice([True, False]),
                "supervisor_escalation": random.choice([True, False]),
            }
        }
        
        event = EventCreate(
            event_id=f"driver_communication_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.APPROVAL_RECEIVED,  # Using as general communication event
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=communication_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Driver communication completed",
            driver_id=driver_id,
            communications_sent=len(communication_data["communications"]),
            driver_condition=communication_data["driver_status"]["current_condition"],
        )
    
    async def _manage_affected_loads(self, driver_id: str, violation_event_id: str):
        """Manage loads affected by HOS violation."""
        
        load_data = {
            "driver_id": driver_id,
            "affected_loads": random.randint(0, 2),
            "load_details": [
                {
                    "load_id": f"LD{random.randint(10000, 99999):06d}",
                    "current_status": random.choice(["in_transit", "at_pickup", "at_delivery"]),
                    "delay_impact_hours": random.randint(2, 12),
                    "customer_notified": random.choice([True, False]),
                    "alternative_transportation": random.choice([True, False]),
                    "penalty_risk": random.choice([True, False]),
                    "revenue_impact": random.uniform(100, 1000),
                }
                for _ in range(random.randint(0, 2))
            ],
            "load_management_actions": [
                {
                    "action": "customer_notification",
                    "timestamp": datetime.utcnow().isoformat(),
                    "customers_notified": random.randint(0, 2),
                    "notification_method": random.choice(["phone", "email", "portal"]),
                },
                {
                    "action": "replacement_driver_search",
                    "timestamp": (datetime.utcnow() + timedelta(minutes=30)).isoformat(),
                    "search_radius_miles": random.randint(50, 200),
                    "potential_drivers_found": random.randint(0, 3),
                },
                {
                    "action": "load_transfer_initiation",
                    "timestamp": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
                    "transfer_status": random.choice(["initiated", "completed", "failed"]),
                    "additional_cost": random.uniform(0, 500),
                }
            ],
            "financial_impact": {
                "delay_costs": random.uniform(100, 800),
                "customer_penalties": random.uniform(0, 300),
                "replacement_driver_cost": random.uniform(0, 400),
                "total_impact": random.uniform(100, 1500),
            }
        }
        
        event = EventCreate(
            event_id=f"load_management_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.DELAY_DETECTED,
            source="simulation",
            entity_type="load",
            entity_id=load_data["load_details"][0]["load_id"] if load_data["load_details"] else "none",
            event_data=load_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Affected loads managed",
            driver_id=driver_id,
            loads_affected=load_data["affected_loads"],
            financial_impact=load_data["financial_impact"]["total_impact"],
        )
    
    async def _adjust_driver_schedule(self, driver_id: str, violation_event_id: str):
        """Adjust driver schedule to ensure compliance."""
        
        schedule_data = {
            "driver_id": driver_id,
            "schedule_adjustments": {
                "current_loads_reassigned": random.randint(0, 2),
                "future_loads_delayed": random.randint(1, 3),
                "mandatory_rest_period_hours": random.uniform(8, 12),
                "next_available_time": (datetime.utcnow() + timedelta(hours=random.uniform(8, 12))).isoformat(),
                "schedule_rebalancing_required": True,
            },
            "compliance_plan": {
                "rest_location": random.choice(["designated_truck_stop", "customer_facility", "safe_parking_area"]),
                "rest_monitoring": random.choice([True, False]),
                "compliance_check_frequency": random.choice([2, 4, 6]),  # hours
                "supervisor_oversight": random.choice([True, False]),
                "medical_evaluation_required": random.choice([True, False]),
            },
            "system_updates": {
                "eld_system_updated": True,
                "dispatch_system_updated": True,
                "schedule_system_updated": True,
                "compliance_system_updated": True,
                "driver_app_notified": True,
            },
            "preventive_measures": {
                "automated_alerts_enabled": True,
                "proactive_monitoring_enabled": True,
                "driver_training_scheduled": random.choice([True, False]),
                "policy_review_required": random.choice([True, False]),
            }
        }
        
        event = EventCreate(
            event_id=f"schedule_adjustment_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.OPTIMIZATION_REQUESTED,
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=schedule_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Driver schedule adjusted",
            driver_id=driver_id,
            mandatory_rest_hours=schedule_data["schedule_adjustments"]["mandatory_rest_period_hours"],
            next_available_time=schedule_data["schedule_adjustments"]["next_available_time"],
        )
    
    async def _generate_compliance_reports(self, driver_id: str, violation_event_id: str):
        """Generate compliance and incident reports."""
        
        report_data = {
            "driver_id": driver_id,
            "reports_generated": [
                {
                    "report_type": "hos_violation_incident",
                    "generated_at": datetime.utcnow().isoformat(),
                    "report_id": f"INC_{random.randint(10000, 99999)}",
                    "submitted_to_regulatory": random.choice([True, False]),
                    "internal_distribution": ["safety", "operations", "management"],
                },
                {
                    "report_type": "compliance_action_plan",
                    "generated_at": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
                    "report_id": f"CAP_{random.randint(10000, 99999)}",
                    "implementation_deadline": (datetime.utcnow() + timedelta(days=7)).isoformat(),
                    "responsible_party": "safety_department",
                }
            ],
            "violation_details": {
                "violation_code": f"HOS{random.randint(100, 999)}",
                "violation_severity": random.choice(["minor", "major", "critical"]),
                "points_assessed": random.randint(1, 5),
                "fines_possible": random.choice([True, False]),
                "estimated_fine_amount": random.uniform(0, 1000) if random.choice([True, False]) else 0,
            },
            "corrective_actions": {
                "immediate_actions_taken": random.randint(2, 5),
                "long_term_actions_planned": random.randint(1, 3),
                "training_required": random.choice([True, False]),
                "policy_changes_needed": random.choice([True, False]),
                "equipment_upgrades_needed": random.choice([True, False]),
            }
        }
        
        event = EventCreate(
            event_id=f"compliance_reports_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.APPROVAL_RECEIVED,  # Using as general reporting event
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=report_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Compliance reports generated",
            driver_id=driver_id,
            reports_generated=len(report_data["reports_generated"]),
            violation_code=report_data["violation_details"]["violation_code"],
        )
    
    async def _implement_preventive_measures(self, driver_id: str, violation_event_id: str):
        """Implement preventive measures to avoid future violations."""
        
        preventive_data = {
            "driver_id": driver_id,
            "preventive_measures": [
                {
                    "measure": "enhanced_eld_monitoring",
                    "description": "Increased ELD monitoring and alert frequency",
                    "implementation_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
                    "responsible": "safety_department",
                    "status": "scheduled",
                },
                {
                    "measure": "driver_training",
                    "description": "HOS compliance refresher training",
                    "implementation_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
                    "responsible": "training_department",
                    "status": "scheduled",
                },
                {
                    "measure": "schedule_optimization",
                    "description": "Automated schedule optimization to prevent HOS issues",
                    "implementation_date": (datetime.utcnow() + timedelta(days=3)).isoformat(),
                    "responsible": "operations_department",
                    "status": "in_progress",
                }
            ],
            "system_improvements": {
                "automated_alerts_enhanced": True,
                "predictive_compliance_monitoring": random.choice([True, False]),
                "integration_with_dispatch_improved": True,
                "mobile_app_enhancements": True,
            },
            "policy_updates": {
                "hos_policy_review_scheduled": True,
                "disciplinary_policy_updated": random.choice([True, False]),
                "incentive_program_modified": random.choice([True, False]),
                "emergency_procedures_revised": True,
            },
            "monitoring_plan": {
                "increased_monitoring_duration_weeks": random.randint(4, 12),
                "weekly_compliance_reviews": True,
                "monthly_performance_evaluations": True,
                "quarterly_audits": True,
            }
        }
        
        event = EventCreate(
            event_id=f"preventive_measures_{int(datetime.utcnow().timestamp())}",
            event_type=EventType.MAINTENANCE_DUE,  # Using as general maintenance/preventive event
            source="simulation",
            entity_type="driver",
            entity_id=driver_id,
            event_data=preventive_data,
            correlation_id=violation_event_id,
        )
        
        await self.event_bus.publish(event.dict())
        
        self.logger.info(
            "Preventive measures implemented",
            driver_id=driver_id,
            measures_implemented=len(preventive_data["preventive_measures"]),
            monitoring_duration_weeks=preventive_data["monitoring_plan"]["increased_monitoring_duration_weeks"],
        )


async def run_hos_violation_simulation():
    """Run HOS violation simulation."""
    
    simulator = HOSViolationSimulation()
    
    # Simulate multiple HOS violation scenarios
    scenarios = [
        {
            "driver_id": "DRV001",
            "violation_type": "driving_hours",
            "severity": "high",
            "current_hours": 11.5
        },
        {
            "driver_id": "DRV002",
            "violation_type": "on_duty_hours",
            "severity": "medium",
            "current_hours": 14.8
        },
        {
            "driver_id": "DRV003",
            "violation_type": "weekly_hours",
            "severity": "critical",
            "current_hours": 65.2
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{'='*60}")
        print(f"Simulating {scenario['violation_type']} violation for driver {scenario['driver_id']}")
        print(f"{'='*60}")
        
        # Simulate HOS violation
        event = await simulator.simulate_hos_violation(
            driver_id=scenario["driver_id"],
            violation_type=scenario["violation_type"],
            severity=scenario["severity"],
            current_hours=scenario["current_hours"]
        )
        
        # Simulate compliance workflow
        await simulator.simulate_hos_compliance_workflow(
            driver_id=scenario["driver_id"],
            violation_event_id=event.event_id
        )
        
        # Wait between scenarios
        await asyncio.sleep(2)
    
    print(f"\n{'='*60}")
    print("HOS violation simulation completed!")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(run_hos_violation_simulation())
