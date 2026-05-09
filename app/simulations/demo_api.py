"""
Demo script for TrueMile Fleet Optimization API.
"""
import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any
import httpx

from app.infrastructure.logging import get_logger

logger = get_logger()


class TrueMileAPIDemo:
    """Demo script for TrueMile API."""
    
    def __init__(self, base_url: str = "http://localhost:8000/api/v1"):
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "X-Tenant-ID": "default"
        }
        self.logger = logger.bind(component="api_demo")
    
    async def run_full_demo(self):
        """Run complete API demonstration."""
        
        self.logger.info("Starting TrueMile API Demo")
        
        async with httpx.AsyncClient() as client:
            try:
                # 1. Health Check
                await self._demo_health_check(client)
                
                # 2. Create Fleet
                fleet_id = await self._demo_create_fleet(client)
                
                # 3. Create Terminals (would be done via fleet creation)
                
                # 4. Create Trucks
                truck_ids = await self._demo_create_trucks(client, fleet_id)
                
                # 5. Create Drivers
                driver_ids = await self._demo_create_drivers(client, fleet_id)
                
                # 6. Create Loads
                load_ids = await self._demo_create_loads(client, fleet_id)
                
                # 7. Create Events
                await self._demo_create_events(client)
                
                # 8. Run Optimization
                await self._demo_optimization(client, load_ids[0] if load_ids else None)
                
                # 9. Create Assignments
                await self._demo_create_assignments(client, load_ids[0], driver_ids[0], truck_ids[0])
                
                # 10. Create Approvals
                await self._demo_create_approvals(client)
                
                # 11. Execute Workflows
                await self._demo_workflows(client)
                
                # 12. Get Metrics
                await self._demo_metrics(client, fleet_id)
                
                self.logger.info("TrueMile API Demo completed successfully")
                
            except Exception as e:
                self.logger.error("Demo failed", error=str(e))
                raise
    
    async def _demo_health_check(self, client: httpx.AsyncClient):
        """Demo health check endpoint."""
        
        print("\n" + "="*60)
        print("1. HEALTH CHECK")
        print("="*60)
        
        try:
            response = await client.get(f"{self.base_url.replace('/api/v1', '')}/health")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health Status: {data['status']}")
                print(f"✅ Service: {data['service']}")
                print(f"✅ Version: {data['version']}")
            else:
                print(f"❌ Health check failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Health check error: {e}")
    
    async def _demo_create_fleet(self, client: httpx.AsyncClient) -> str:
        """Demo fleet creation."""
        
        print("\n" + "="*60)
        print("2. CREATE FLEET")
        print("="*60)
        
        fleet_data = {
            "name": "Demo Fleet Operations",
            "code": "DEMO001",
            "description": "Demo fleet for API demonstration",
            "max_driving_hours_per_day": 11.0,
            "max_on_duty_hours_per_day": 14.0,
            "max_driving_hours_per_week": 60.0,
            "optimization_enabled": True,
            "auto_reoptimize": True,
            "reoptimize_interval_minutes": 60
        }
        
        try:
            response = await client.post(
                f"{self.base_url}/fleet",
                json=fleet_data,
                headers=self.headers
            )
            
            if response.status_code == 200:
                fleet = response.json()
                fleet_id = fleet["id"]
                print(f"✅ Fleet Created: {fleet['name']} ({fleet['code']})")
                print(f"✅ Fleet ID: {fleet_id}")
                return fleet_id
            else:
                print(f"❌ Fleet creation failed: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Fleet creation error: {e}")
            return None
    
    async def _demo_create_trucks(self, client: httpx.AsyncClient, fleet_id: str) -> list:
        """Demo truck creation."""
        
        print("\n" + "="*60)
        print("3. CREATE TRUCKS")
        print("="*60)
        
        truck_configs = [
            {
                "unit_number": "DEMO-TRK-001",
                "license_plate": "DEMO1234",
                "vin": "1FT8W3BT8DEMO12345",
                "make": "Freightliner",
                "model": "Cascadia",
                "year": 2023,
                "capacity_weight": 45000,
                "trailer_type": "dry_van",
                "hazmat_certified": False,
                "refrigerated": False
            },
            {
                "unit_number": "DEMO-TRK-002",
                "license_plate": "DEMO5678",
                "vin": "1FT8W3BT8DEMO67890",
                "make": "Volvo",
                "model": "VNL",
                "year": 2022,
                "capacity_weight": 48000,
                "trailer_type": "reefer",
                "hazmat_certified": True,
                "refrigerated": True
            }
        ]
        
        truck_ids = []
        
        for i, truck_config in enumerate(truck_configs, 1):
            try:
                response = await client.post(
                    f"{self.base_url}/fleet/{fleet_id}/trucks",
                    json=truck_config,
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    truck = response.json()
                    truck_id = truck["id"]
                    truck_ids.append(truck_id)
                    print(f"✅ Truck {i} Created: {truck['unit_number']} ({truck['make']} {truck['model']})")
                else:
                    print(f"❌ Truck {i} creation failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Truck {i} creation error: {e}")
        
        return truck_ids
    
    async def _demo_create_drivers(self, client: httpx.AsyncClient, fleet_id: str) -> list:
        """Demo driver creation."""
        
        print("\n" + "="*60)
        print("4. CREATE DRIVERS")
        print("="*60)
        
        driver_configs = [
            {
                "employee_id": "DEMO-DRV-001",
                "first_name": "John",
                "last_name": "DemoDriver",
                "phone": "555-123-4567",
                "email": "john.demo@truemile.com",
                "cdl_number": "CDLDEMO123456",
                "cdl_state": "IL",
                "hazmat_endorsement": False,
                "doubles_endorsement": True,
                "tanker_endorsement": False
            },
            {
                "employee_id": "DEMO-DRV-002",
                "first_name": "Jane",
                "last_name": "DemoDriver",
                "phone": "555-987-6543",
                "email": "jane.demo@truemile.com",
                "cdl_number": "CDLDEMO789012",
                "cdl_state": "IL",
                "hazmat_endorsement": True,
                "doubles_endorsement": False,
                "tanker_endorsement": True
            }
        ]
        
        driver_ids = []
        
        for i, driver_config in enumerate(driver_configs, 1):
            try:
                response = await client.post(
                    f"{self.base_url}/fleet/{fleet_id}/drivers",
                    json=driver_config,
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    driver = response.json()
                    driver_id = driver["id"]
                    driver_ids.append(driver_id)
                    print(f"✅ Driver {i} Created: {driver['first_name']} {driver['last_name']} ({driver['employee_id']})")
                else:
                    print(f"❌ Driver {i} creation failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Driver {i} creation error: {e}")
        
        return driver_ids
    
    async def _demo_create_loads(self, client: httpx.AsyncClient, fleet_id: str) -> list:
        """Demo load creation."""
        
        print("\n" + "="*60)
        print("5. CREATE LOADS")
        print("="*60)
        
        load_configs = [
            {
                "load_number": "DEMO-LD-001",
                "customer_name": "Demo Customer Corp",
                "origin_address": "1234 Logistics Blvd",
                "origin_city": "Chicago",
                "origin_state": "IL",
                "origin_zip": "60601",
                "origin_latitude": 41.8781,
                "origin_longitude": -87.6298,
                "destination_address": "4567 Market St",
                "destination_city": "Boston",
                "destination_state": "MA",
                "destination_zip": "02101",
                "destination_latitude": 42.3601,
                "destination_longitude": -71.0589,
                "weight": 25000,
                "commodity_type": "Electronics",
                "hazardous_material": False,
                "temperature_controlled": False,
                "required_equipment": "dry_van",
                "priority": "normal",
                "revenue": 2500.00,
                "estimated_miles": 1000
            },
            {
                "load_number": "DEMO-LD-002",
                "customer_name": "Demo Logistics Inc",
                "origin_address": "7890 Shipping Ave",
                "origin_city": "Dallas",
                "origin_state": "TX",
                "origin_zip": "75201",
                "origin_latitude": 32.7767,
                "origin_longitude": -96.7970,
                "destination_address": "3211 Commerce Way",
                "destination_city": "Atlanta",
                "destination_state": "GA",
                "destination_zip": "30301",
                "destination_latitude": 33.7490,
                "destination_longitude": -84.3880,
                "weight": 35000,
                "commodity_type": "Food Products",
                "hazardous_material": False,
                "temperature_controlled": True,
                "required_equipment": "reefer",
                "priority": "high",
                "revenue": 4200.00,
                "estimated_miles": 800
            }
        ]
        
        load_ids = []
        
        for i, load_config in enumerate(load_configs, 1):
            try:
                response = await client.post(
                    f"{self.base_url}/loads",
                    json=load_config,
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    load = response.json()
                    load_id = load["id"]
                    load_ids.append(load_id)
                    print(f"✅ Load {i} Created: {load['load_number']} - {load['origin_city']} to {load['destination_city']}")
                    print(f"   Revenue: ${load['revenue']:.2f}, Miles: {load['estimated_miles']:.0f}")
                else:
                    print(f"❌ Load {i} creation failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Load {i} creation error: {e}")
        
        return load_ids
    
    async def _demo_create_events(self, client: httpx.AsyncClient):
        """Demo event creation."""
        
        print("\n" + "="*60)
        print("6. CREATE EVENTS")
        print("="*60)
        
        events = [
            {
                "event_id": "demo-event-001",
                "event_type": "truck_breakdown",
                "source": "demo_simulation",
                "entity_type": "truck",
                "entity_id": "DEMO-TRK-001",
                "event_data": {
                    "breakdown_type": "engine_failure",
                    "severity": "medium",
                    "location": {
                        "city": "Chicago",
                        "state": "IL",
                        "lat": 41.8781,
                        "lng": -87.6298
                    },
                    "estimated_downtime_hours": 4
                }
            },
            {
                "event_id": "demo-event-002",
                "event_type": "load_created",
                "source": "demo_simulation",
                "entity_type": "load",
                "entity_id": "DEMO-LD-001",
                "event_data": {
                    "load_priority": "normal",
                    "customer": "Demo Customer Corp",
                    "revenue": 2500.00
                }
            }
        ]
        
        for i, event_data in enumerate(events, 1):
            try:
                response = await client.post(
                    f"{self.base_url}/events",
                    json=event_data,
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    print(f"✅ Event {i} Created: {event_data['event_type']} for {event_data['entity_id']}")
                else:
                    print(f"❌ Event {i} creation failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Event {i} creation error: {e}")
    
    async def _demo_optimization(self, client: httpx.AsyncClient, load_id: str = None):
        """Demo optimization endpoints."""
        
        print("\n" + "="*60)
        print("7. OPTIMIZATION DEMO")
        print("="*60)
        
        if not load_id:
            print("⚠️  No load ID available for optimization demo")
            return
        
        # Load assignment optimization
        try:
            optimization_request = {
                "optimization_type": "load_assignment",
                "parameters": {
                    "load_id": load_id
                },
                "priority": "high",
                "max_results": 5
            }
            
            response = await client.post(
                f"{self.base_url}/optimization/run",
                json=optimization_request,
                headers=self.headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Optimization Completed: {result['optimization_type']}")
                print(f"   Recommendations: {len(result.get('recommendations', []))}")
                print(f"   Execution Time: {result.get('execution_time_seconds', 0):.2f}s")
                print(f"   Success: {result.get('success', False)}")
                
                if result.get('recommendations'):
                    for i, rec in enumerate(result['recommendations'][:3], 1):
                        print(f"   Recommendation {i}: Score {rec.get('score', 0):.2f}")
                        print(f"     Driver: {rec.get('driver_name', 'N/A')}")
                        print(f"     Truck: {rec.get('truck_unit', 'N/A')}")
            else:
                print(f"❌ Optimization failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Optimization error: {e}")
    
    async def _demo_create_assignments(self, client: httpx.AsyncClient, load_id: str, driver_id: str, truck_id: str):
        """Demo assignment creation."""
        
        print("\n" + "="*60)
        print("8. CREATE ASSIGNMENTS")
        print("="*60)
        
        assignment_data = {
            "assignment_number": "DEMO-AS-001",
            "driver_id": driver_id,
            "truck_id": truck_id,
            "estimated_pickup_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
            "estimated_delivery_time": (datetime.utcnow() + timedelta(hours=24)).isoformat(),
            "driver_pay": 500.00,
            "route_miles": 1000
        }
        
        try:
            response = await client.post(
                f"{self.base_url}/loads/{load_id}/assignments",
                json=assignment_data,
                headers=self.headers
            )
            
            if response.status_code == 200:
                assignment = response.json()
                print(f"✅ Assignment Created: {assignment['assignment_number']}")
                print(f"   Driver Pay: ${assignment['driver_pay']:.2f}")
                print(f"   Route Miles: {assignment['route_miles']:.0f}")
                
                # Approve the assignment
                await self._demo_approve_assignment(client, load_id, assignment['id'])
            else:
                print(f"❌ Assignment creation failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Assignment creation error: {e}")
    
    async def _demo_approve_assignment(self, client: httpx.AsyncClient, load_id: str, assignment_id: str):
        """Demo assignment approval."""
        
        try:
            response = await client.post(
                f"{self.base_url}/loads/{load_id}/assignments/{assignment_id}/approve",
                headers=self.headers
            )
            
            if response.status_code == 200:
                print(f"✅ Assignment Approved")
            else:
                print(f"❌ Assignment approval failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Assignment approval error: {e}")
    
    async def _demo_create_approvals(self, client: httpx.AsyncClient):
        """Demo approval creation."""
        
        print("\n" + "="*60)
        print("9. CREATE APPROVALS")
        print("="*60)
        
        approval_data = {
            "approval_type": "driver_reassignment",
            "title": "Demo Driver Reassignment Request",
            "description": "Request approval to reassign driver due to truck maintenance",
            "request_data": {
                "reason": "scheduled_maintenance",
                "current_driver_id": "DEMO-DRV-001",
                "replacement_driver_id": "DEMO-DRV-002",
                "truck_id": "DEMO-TRK-001"
            },
            "required_approvers": 1
        }
        
        try:
            response = await client.post(
                f"{self.base_url}/approvals",
                json=approval_data,
                headers=self.headers
            )
            
            if response.status_code == 200:
                approval = response.json()
                print(f"✅ Approval Created: {approval['approval_id']}")
                print(f"   Type: {approval['approval_type']}")
                print(f"   Status: {approval['status']}")
                
                # Approve the request
                await self._demo_approve_request(client, approval['approval_id'])
            else:
                print(f"❌ Approval creation failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Approval creation error: {e}")
    
    async def _demo_approve_request(self, client: httpx.AsyncClient, approval_id: str):
        """Demo approval request approval."""
        
        try:
            response = await client.post(
                f"{self.base_url}/approvals/{approval_id}/approve",
                json={"comments": "Demo approval - approved for demonstration"},
                headers=self.headers
            )
            
            if response.status_code == 200:
                print(f"✅ Approval Request Approved")
            else:
                print(f"❌ Approval request approval failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Approval request approval error: {e}")
    
    async def _demo_workflows(self, client: httpx.AsyncClient):
        """Demo workflow execution."""
        
        print("\n" + "="*60)
        print("10. WORKFLOW DEMO")
        print("="*60)
        
        # Get available workflow types
        try:
            response = await client.get(
                f"{self.base_url}/workflows/types/list",
                headers=self.headers
            )
            
            if response.status_code == 200:
                workflow_types = response.json()
                print(f"✅ Available Workflow Types: {len(workflow_types)}")
                
                for wf in workflow_types[:3]:  # Show first 3
                    print(f"   - {wf['type']}: {wf['name']}")
                    print(f"     {wf['description']}")
                
                # Execute a workflow
                await self._demo_execute_workflow(client, workflow_types[0]['type'] if workflow_types else None)
            else:
                print(f"❌ Failed to get workflow types: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Workflow demo error: {e}")
    
    async def _demo_execute_workflow(self, client: httpx.AsyncClient, workflow_type: str = None):
        """Demo workflow execution."""
        
        if not workflow_type:
            print("⚠️  No workflow type available for execution demo")
            return
        
        try:
            workflow_request = {
                "trigger_event": {
                    "event_type": "truck_breakdown",
                    "entity_id": "DEMO-TRK-001",
                    "data": {
                        "breakdown_type": "engine_failure",
                        "severity": "medium"
                    }
                },
                "initial_data": {
                    "priority": "high",
                    "auto_approve": False
                }
            }
            
            response = await client.post(
                f"{self.base_url}/workflows/{workflow_type}/execute",
                json=workflow_request,
                headers=self.headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Workflow Executed: {workflow_type}")
                print(f"   Workflow ID: {result.get('workflow_id', 'N/A')}")
                print(f"   Status: {result.get('status', 'N/A')}")
            else:
                print(f"❌ Workflow execution failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Workflow execution error: {e}")
    
    async def _demo_metrics(self, client: httpx.AsyncClient, fleet_id: str = None):
        """Demo metrics endpoints."""
        
        print("\n" + "="*60)
        print("11. METRICS DEMO")
        print("="*60)
        
        # System metrics
        try:
            response = await client.get(
                f"{self.base_url}/metrics/system",
                headers=self.headers
            )
            
            if response.status_code == 200:
                metrics = response.json()
                print(f"✅ System Metrics:")
                print(f"   Events Processed: {metrics.get('total_events_processed', 0):,}")
                print(f"   Active Workflows: {metrics.get('active_workflows', 0)}")
                print(f"   System Uptime: {metrics.get('system_uptime_seconds', 0):,} seconds")
                print(f"   Average Optimization Time: {metrics.get('average_optimization_time', 0):.2f}s")
            else:
                print(f"❌ Failed to get system metrics: {response.status_code}")
                
        except Exception as e:
            print(f"❌ System metrics error: {e}")
        
        # Fleet metrics
        if fleet_id:
            try:
                response = await client.get(
                    f"{self.base_url}/metrics/fleet/{fleet_id}",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    metrics = response.json()
                    print(f"✅ Fleet Metrics:")
                    print(f"   Total Trucks: {metrics.get('total_trucks', 0)}")
                    print(f"   Available Trucks: {metrics.get('available_trucks', 0)}")
                    print(f"   Total Drivers: {metrics.get('total_drivers', 0)}")
                    print(f"   Available Drivers: {metrics.get('available_drivers', 0)}")
                    print(f"   Active Assignments: {metrics.get('active_assignments', 0)}")
                    print(f"   Utilization Rate: {metrics.get('utilization_rate', 0):.1f}%")
                else:
                    print(f"❌ Failed to get fleet metrics: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Fleet metrics error: {e}")
        
        # Health check
        try:
            response = await client.get(
                f"{self.base_url}/metrics/health",
                headers=self.headers
            )
            
            if response.status_code == 200:
                health = response.json()
                print(f"✅ System Health:")
                print(f"   Status: {health.get('status', 'unknown')}")
                print(f"   Uptime: {health.get('uptime_seconds', 0):,} seconds")
                
                components = health.get('components', {})
                for component, status in components.items():
                    comp_status = status.get('status', 'unknown')
                    print(f"   {component.title()}: {comp_status}")
            else:
                print(f"❌ Failed to get health status: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Health status error: {e}")


async def main():
    """Main demo function."""
    
    print("TrueMile Fleet Optimization API Demo")
    print("====================================")
    print("This demo will showcase all major API endpoints")
    print("Make sure the TrueMile API is running on http://localhost:8000")
    print()
    
    # Wait for user confirmation
    input("Press Enter to start the demo...")
    
    # Run the demo
    demo = TrueMileAPIDemo()
    await demo.run_full_demo()
    
    print("\n" + "="*60)
    print("DEMO COMPLETED")
    print("="*60)
    print("Check the API documentation at: http://localhost:8000/docs")
    print("Check the system health at: http://localhost:8000/health")


if __name__ == "__main__":
    asyncio.run(main())
