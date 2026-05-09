"""
Complete demo scenario for TrueMile Fleet Optimization System.
This script demonstrates all key features for the Loom recording.
"""
import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
import httpx

from app.infrastructure.logging import get_logger
from app.simulations.realistic_demo_logs import get_realistic_demo_logs

logger = get_logger()


class CompleteDemoScenario:
    """Complete demo scenario for Loom recording."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api/v1"):
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "X-Tenant-ID": "demo_fleet"
        }
        self.logger = logger.bind(component="complete_demo")
        self.fleet_id = None
        self.truck_ids = []
        self.driver_ids = []
        self.load_ids = []
        self.workflow_ids = []
        self.optimization_ids = []
    
    async def run_complete_scenario(self):
        """Run the complete demo scenario for Loom recording."""
        
        self.logger.info("Starting Complete Demo Scenario for Loom Recording")
        
        async with httpx.AsyncClient() as client:
            try:
                # Phase 1: System Setup and Health Check
                await self._phase_1_system_setup(client)
                
                # Phase 2: Fleet Creation and Setup
                await self._phase_2_fleet_setup(client)
                
                # Phase 3: Load Creation and Initial Assignment
                await self._phase_3_load_creation(client)
                
                # Phase 4: Initial Optimization
                await self._phase_4_initial_optimization(client)
                
                # Phase 5: Truck Breakdown Event and Response
                await self._phase_5_truck_breakdown(client)
                
                # Phase 6: Rolling Optimization and Recovery
                await self._phase_6_rolling_optimization(client)
                
                # Phase 7: Human-in-the-Loop Approval
                await self._phase_7_approval_workflow(client)
                
                # Phase 8: Metrics and Monitoring
                await self._phase_8_metrics_monitoring(client)
                
                # Phase 9: Demo Summary
                await self._phase_9_demo_summary(client)
                
                self.logger.info("Complete Demo Scenario finished successfully")
                
            except Exception as e:
                self.logger.error("Demo scenario failed", error=str(e))
                raise
    
    async def _phase_1_system_setup(self, client: httpx.AsyncClient):
        """Phase 1: System Setup and Health Check"""
        self.logger.info("=== PHASE 1: SYSTEM SETUP AND HEALTH CHECK ===")
        
        # Health Check
        response = await client.get(f"{self.base_url.replace('/api/v1', '')}/health")
        if response.status_code == 200:
            health = response.json()
            self.logger.info("System health check passed", status=health["status"])
            print(f"✅ System Health: {health['status']}")
        else:
            raise Exception("Health check failed")
        
        # Check API Documentation
        response = await client.get(f"{self.base_url.replace('/api/v1', '')}/docs")
        if response.status_code == 200:
            print("✅ API Documentation Available")
        
        # Display realistic logs
        logs = get_realistic_demo_logs()
        print("📋 Demo Logs Ready:")
        print(f"  - Optimization Logs: {len(logs['optimization_logs'])} entries")
        print(f"  - Workflow Traces: {len(logs['workflow_traces'])} entries")
        print(f"  - Rolling Optimization: {len(logs['rolling_optimization'])} entries")
        print(f"  - Tenant Isolation: {len(logs['tenant_isolation'])} entries")
        print(f"  - Orchestration Reliability: {len(logs['orchestration_reliability'])} entries")
    
    async def _phase_2_fleet_setup(self, client: httpx.AsyncClient):
        """Phase 2: Fleet Creation and Setup"""
        self.logger.info("=== PHASE 2: FLEET CREATION AND SETUP ===")
        
        # Create Fleet
        fleet_data = {
            "name": "Demo Fleet - Chicago Operations",
            "code": "DEMO_CHI",
            "description": "Demo fleet for Loom recording",
            "contact_email": "demo@truemile.ai",
            "contact_phone": "+1-555-0123-4567"
        }
        
        response = await client.post(f"{self.base_url}/fleet", json=fleet_data, headers=self.headers)
        if response.status_code == 200:
            fleet = response.json()
            self.fleet_id = fleet["id"]
            print(f"✅ Fleet Created: {fleet['name']} (ID: {self.fleet_id})")
        else:
            raise Exception("Failed to create fleet")
        
        # Create Trucks
        truck_data = {
            "unit_number": "TRK-001",
            "license_plate": "DEMO-001",
            "vehicle_type": "tractor",
            "capacity_cubic_feet": 3000,
            "capacity_pounds": 45000,
            "fuel_type": "diesel",
            "make": "Freightliner",
            "model": "Cascadia",
            "year": 2023
        }
        
        response = await client.post(f"{self.base_url}/fleet/{self.fleet_id}/trucks", 
                                   json=truck_data, headers=self.headers)
        if response.status_code == 200:
            truck = response.json()
            self.truck_ids.append(truck["id"])
            print(f"✅ Truck Created: {truck['unit_number']}")
        
        # Create Drivers
        driver_data = {
            "employee_id": "DRV-001",
            "first_name": "John",
            "last_name": "Smith",
            "license_number": "CDL-DEMO-001",
            "license_class": "A",
            "phone": "+1-555-0123-4568",
            "email": "john.smith@demo.com",
            "hire_date": "2023-01-15",
            "experience_years": 5
        }
        
        response = await client.post(f"{self.base_url}/fleet/{self.fleet_id}/drivers", 
                                   json=driver_data, headers=self.headers)
        if response.status_code == 200:
            driver = response.json()
            self.driver_ids.append(driver["id"])
            print(f"✅ Driver Created: {driver['first_name']} {driver['last_name']}")
    
    async def _phase_3_load_creation(self, client: httpx.AsyncClient):
        """Phase 3: Load Creation and Initial Assignment"""
        self.logger.info("=== PHASE 3: LOAD CREATION AND INITIAL ASSIGNMENT ===")
        
        # Create Loads
        load_data = {
            "load_number": "LD-001",
            "customer_name": "Demo Customer",
            "customer_reference": "REF-001",
            "pickup_location": {
                "address": "123 Main St, Chicago, IL",
                "latitude": 41.8781,
                "longitude": -87.6298,
                "city": "Chicago",
                "state": "IL",
                "zip_code": "60601"
            },
            "dropoff_location": {
                "address": "456 Oak Ave, Indianapolis, IN",
                "latitude": 39.7684,
                "longitude": -86.1581,
                "city": "Indianapolis",
                "state": "IN",
                "zip_code": "46201"
            },
            "pickup_time": "2024-05-08T14:00:00Z",
            "dropoff_time": "2024-05-08T20:00:00Z",
            "weight_pounds": 35000,
            "volume_cubic_feet": 2500,
            "commodity": "Electronics",
            "priority": "normal",
            "rate": 1500.00
        }
        
        response = await client.post(f"{self.base_url}/loads", json=load_data, headers=self.headers)
        if response.status_code == 200:
            load = response.json()
            self.load_ids.append(load["id"])
            print(f"✅ Load Created: {load['load_number']} ({load['pickup_location']['city']} → {load['dropoff_location']['city']})")
        
        # Create Assignment
        assignment_data = {
            "load_id": self.load_ids[0],
            "truck_id": self.truck_ids[0],
            "driver_id": self.driver_ids[0],
            "status": "assigned",
            "assigned_time": "2024-05-08T10:00:00Z"
        }
        
        response = await client.post(f"{self.base_url}/loads/assignments", 
                                   json=assignment_data, headers=self.headers)
        if response.status_code == 200:
            assignment = response.json()
            print(f"✅ Assignment Created: Load {assignment['load_id']} → Truck {assignment['truck_id']} → Driver {assignment['driver_id']}")
    
    async def _phase_4_initial_optimization(self, client: httpx.AsyncClient):
        """Phase 4: Initial Optimization"""
        self.logger.info("=== PHASE 4: INITIAL OPTIMIZATION ===")
        
        # Run Load Assignment Optimization
        optimization_request = {
            "optimization_type": "load_assignment",
            "parameters": {
                "max_driving_hours": 11.0,
                "max_on_duty_hours": 14.0,
                "optimization_window": "24h"
            },
            "constraints": {
                "hard_constraints": ["HOS compliance", "vehicle capacity", "driver availability"],
                "soft_constraints": ["fuel efficiency", "driver preference"]
            },
            "priority": "high"
        }
        
        response = await client.post(f"{self.base_url}/optimization/run", 
                                   json=optimization_request, headers=self.headers)
        if response.status_code == 200:
            optimization = response.json()
            self.optimization_ids.append(optimization["run_id"])
            print(f"✅ Optimization Started: {optimization['run_id']} ({optimization['status']})")
            
            # Wait for optimization to complete
            await asyncio.sleep(2)
            
            # Get optimization results
            response = await client.get(f"{self.base_url}/optimization/run/{optimization['run_id']}", 
                                      headers=self.headers)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Optimization Completed: {result['status']} (Score: {result.get('score', 0):.2f})")
                
                # Display recommendations
                if "recommendations" in result:
                    for i, rec in enumerate(result["recommendations"][:2]):
                        print(f"   Recommendation {i+1}: {rec.get('reasoning', 'N/A')}")
    
    async def _phase_5_truck_breakdown(self, client: httpx.AsyncClient):
        """Phase 5: Truck Breakdown Event and Response"""
        self.logger.info("=== PHASE 5: TRUCK BREAKDOWN EVENT AND RESPONSE ===")
        
        # Create Truck Breakdown Event
        event_data = {
            "event_type": "truck_breakdown",
            "entity_type": "truck",
            "entity_id": self.truck_ids[0],
            "source": "driver_report",
            "event_data": {
                "location": {
                    "latitude": 41.8781,
                    "longitude": -87.6298,
                    "address": "I-90 near Chicago, IL",
                    "city": "Chicago",
                    "state": "IL"
                },
                "issue": "Engine failure",
                "severity": "high",
                "description": "Engine overheating, truck stopped on highway",
                "driver_id": self.driver_ids[0],
                "estimated_downtime_hours": 4
            },
            "priority": "high"
        }
        
        response = await client.post(f"{self.base_url}/events", json=event_data, headers=self.headers)
        if response.status_code == 200:
            event = response.json()
            print(f"✅ Truck Breakdown Event Created: {event['id']}")
            print(f"   Location: {event['event_data']['location']['address']}")
            print(f"   Issue: {event['event_data']['issue']}")
        
        # Wait for workflow to trigger
        await asyncio.sleep(1)
        
        # Check for triggered workflows
        response = await client.get(f"{self.base_url}/workflows", headers=self.headers)
        if response.status_code == 200:
            workflows = response.json()
            for workflow in workflows["items"]:
                if workflow["workflow_type"] == "truck_breakdown_recovery":
                    self.workflow_ids.append(workflow["id"])
                    print(f"✅ Workflow Triggered: {workflow['workflow_type']} ({workflow['status']})")
    
    async def _phase_6_rolling_optimization(self, client: httpx.AsyncClient):
        """Phase 6: Rolling Optimization and Recovery"""
        self.logger.info("=== PHASE 6: ROLLING OPTIMIZATION AND RECOVERY ===")
        
        # Create additional load to trigger rolling optimization
        new_load_data = {
            "load_number": "LD-002",
            "customer_name": "Urgent Customer",
            "customer_reference": "URGENT-001",
            "pickup_location": {
                "address": "789 Pine St, Chicago, IL",
                "latitude": 41.8781,
                "longitude": -87.6298,
                "city": "Chicago",
                "state": "IL",
                "zip_code": "60602"
            },
            "dropoff_location": {
                "address": "321 Elm St, Milwaukee, WI",
                "latitude": 43.0389,
                "longitude": -87.9065,
                "city": "Milwaukee",
                "state": "WI",
                "zip_code": "53201"
            },
            "pickup_time": "2024-05-08T15:00:00Z",
            "dropoff_time": "2024-05-08T19:00:00Z",
            "weight_pounds": 28000,
            "volume_cubic_feet": 2000,
            "commodity": "Medical Supplies",
            "priority": "high",
            "rate": 1800.00
        }
        
        response = await client.post(f"{self.base_url}/loads", json=new_load_data, headers=self.headers)
        if response.status_code == 200:
            load = response.json()
            self.load_ids.append(load["id"])
            print(f"✅ Urgent Load Created: {load['load_number']} (Priority: {load['priority']})")
        
        # Run Rolling Optimization
        rolling_optimization = {
            "optimization_type": "load_assignment",
            "parameters": {
                "rolling_window": "2h",
                "minimize_disruption": True,
                "affected_assignments": [self.load_ids[0]]
            },
            "constraints": {
                "hard_constraints": ["HOS compliance", "vehicle capacity"],
                "soft_constraints": ["customer priority", "fuel efficiency"]
            },
            "priority": "high"
        }
        
        response = await client.post(f"{self.base_url}/optimization/run", 
                                   json=rolling_optimization, headers=self.headers)
        if response.status_code == 200:
            optimization = response.json()
            print(f"✅ Rolling Optimization Started: {optimization['run_id']}")
        
        # Wait for optimization
        await asyncio.sleep(2)
        
        # Check fleet schedule
        response = await client.get(f"{self.base_url}/fleet/{self.fleet_id}/schedule", 
                                  headers=self.headers)
        if response.status_code == 200:
            schedule = response.json()
            print(f"✅ Fleet Schedule Retrieved: {len(schedule['schedule_items'])} assignments")
    
    async def _phase_7_approval_workflow(self, client: httpx.AsyncClient):
        """Phase 7: Human-in-the-Loop Approval"""
        self.logger.info("=== PHASE 7: HUMAN-IN-THE-LOOP APPROVAL ===")
        
        # Create approval request for critical reassignment
        approval_data = {
            "title": "Critical Load Reassignment Approval",
            "description": "Approve reassignment of urgent medical supplies load due to truck breakdown",
            "approval_type": "load_reassignment",
            "entity_type": "load",
            "entity_id": self.load_ids[1],
            "requester_id": "system",
            "priority": "high",
            "approval_data": {
                "old_assignment": {
                    "load_id": self.load_ids[1],
                    "truck_id": self.truck_ids[0],
                    "driver_id": self.driver_ids[0]
                },
                "new_assignment": {
                    "load_id": self.load_ids[1],
                    "truck_id": self.truck_ids[0],  # Same truck, different driver
                    "driver_id": self.driver_ids[0],  # Same driver, different timing
                    "reason": "Truck breakdown recovery"
                },
                "impact_assessment": {
                    "delay_minutes": 120,
                    "cost_impact": 250.00,
                    "customer_impact": "medium"
                }
            },
            "required_approvers": ["dispatch_manager"],
            "timeout_minutes": 30
        }
        
        response = await client.post(f"{self.base_url}/approvals", json=approval_data, headers=self.headers)
        if response.status_code == 200:
            approval = response.json()
            print(f"✅ Approval Request Created: {approval['id']}")
            print(f"   Type: {approval['approval_type']}")
            print(f"   Priority: {approval['priority']}")
        
        # Approve the request (simulating human approval)
        await asyncio.sleep(1)
        
        response = await client.put(f"{self.base_url}/approvals/{approval['id']}/approve", 
                                   json={"approver_id": "dispatch_manager", "comments": "Approved for urgent delivery"}, 
                                   headers=self.headers)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Approval Approved: {result['status']}")
    
    async def _phase_8_metrics_monitoring(self, client: httpx.AsyncClient):
        """Phase 8: Metrics and Monitoring"""
        self.logger.info("=== PHASE 8: METRICS AND MONITORING ===")
        
        # Get System Metrics
        response = await client.get(f"{self.base_url}/metrics/system", headers=self.headers)
        if response.status_code == 200:
            metrics = response.json()
            print(f"✅ System Metrics:")
            print(f"   API Response Time: {metrics.get('api_response_time_ms', 0)}ms")
            print(f"   Event Processing Rate: {metrics.get('event_processing_rate', 0)} events/sec")
            print(f"   Workflow Success Rate: {metrics.get('workflow_success_rate', 0):.2%}")
        
        # Get Fleet Metrics
        response = await client.get(f"{self.base_url}/metrics/fleet", 
                                  params={"fleet_id": self.fleet_id}, headers=self.headers)
        if response.status_code == 200:
            fleet_metrics = response.json()
            print(f"✅ Fleet Metrics:")
            print(f"   Total Trucks: {fleet_metrics.get('total_trucks', 0)}")
            print(f"   Available Trucks: {fleet_metrics.get('available_trucks', 0)}")
            print(f"   Utilization Rate: {fleet_metrics.get('utilization_rate', 0):.2%}")
            print(f"   On-Time Performance: {fleet_metrics.get('on_time_performance', 0):.2%}")
        
        # Get Optimization Metrics
        response = await client.get(f"{self.base_url}/metrics/optimization", headers=self.headers)
        if response.status_code == 200:
            opt_metrics = response.json()
            print(f"✅ Optimization Metrics:")
            print(f"   Total Optimizations: {opt_metrics.get('total_optimizations', 0)}")
            print(f"   Success Rate: {opt_metrics.get('success_rate', 0):.2%}")
            print(f"   Average Execution Time: {opt_metrics.get('average_execution_time', 0):.2f}s")
            print(f"   Total Cost Savings: ${opt_metrics.get('total_cost_savings', 0):.2f}")
    
    async def _phase_9_demo_summary(self, client: httpx.AsyncClient):
        """Phase 9: Demo Summary"""
        self.logger.info("=== PHASE 9: DEMO SUMMARY ===")
        
        print("\n🎉 COMPLETE DEMO SCENARIO SUMMARY")
        print("=" * 50)
        print(f"✅ Fleet Created: {self.fleet_id}")
        print(f"✅ Trucks Created: {len(self.truck_ids)}")
        print(f"✅ Drivers Created: {len(self.driver_ids)}")
        print(f"✅ Loads Created: {len(self.load_ids)}")
        print(f"✅ Optimizations Run: {len(self.optimization_ids)}")
        print(f"✅ Workflows Triggered: {len(self.workflow_ids)}")
        print("=" * 50)
        
        print("\n🎯 KEY DEMONSTRATED FEATURES:")
        print("✅ Multi-Tenant Architecture")
        print("✅ Event-Driven Operations")
        print("✅ Real-Time Optimization")
        print("✅ Human-in-the-Loop Approvals")
        print("✅ Rolling Optimization")
        print("✅ Workflow Orchestration")
        print("✅ Metrics and Monitoring")
        print("✅ Resilient Error Handling")
        
        print("\n🚀 ENGINEERING HIGHLIGHTS:")
        print("✅ Clean Modular Architecture")
        print("✅ Async/Non-Blocking Operations")
        print("✅ Structured Logging")
        print("✅ Type Safety with Pydantic")
        print("✅ RESTful API Design")
        print("✅ Production-Ready Infrastructure")
        
        print("\n📊 BUSINESS VALUE:")
        print("✅ Operational Efficiency")
        print("✅ Cost Optimization")
        print("✅ Safety & Compliance")
        print("✅ Real-Time Decision Support")
        print("✅ Scalable Fleet Management")
        
        print("\n🎬 READY FOR LOOM RECORDING!")
        print("The TrueMile Fleet Optimization System demonstrates:")
        print("- Strong backend engineering capabilities")
        print("- Operational AI expertise")
        print("- Production-ready architecture")
        print("- Business value creation")


async def main():
    """Main function to run the complete demo scenario."""
    demo = CompleteDemoScenario()
    await demo.run_complete_scenario()


if __name__ == "__main__":
    asyncio.run(main())
