"""
Simulated Samsara ELD API integration.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import asyncio
import random

from app.infrastructure.logging import get_logger
from app.infrastructure.config import settings

logger = get_logger()


class SamsaraClient:
    """Simulated Samsara ELD API client."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.samsara_api_key
        self.base_url = settings.samsara_api_base_url
        self.logger = logger.bind(component="samsara_client")
    
    async def get_vehicle_location(self, vehicle_id: str) -> Dict[str, Any]:
        """Get current vehicle location."""
        try:
            # Simulate API call delay
            await asyncio.sleep(0.5)
            
            # Generate mock location data
            latitude = 40.7128 + random.uniform(-0.1, 0.1)
            longitude = -74.0060 + random.uniform(-0.1, 0.1)
            
            location_data = {
                "vehicleId": vehicle_id,
                "location": {
                    "latitude": latitude,
                    "longitude": longitude,
                    "address": f"123 Mock St, New York, NY",
                    "speedMph": random.uniform(0, 65),
                    "heading": random.uniform(0, 360),
                },
                "engineStatus": {
                    "isEngineOn": random.choice([True, False]),
                    "fuelLevelPercent": random.uniform(10, 95),
                    "engineHours": random.uniform(1000, 10000),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            self.logger.debug(
                "Retrieved vehicle location",
                vehicle_id=vehicle_id,
                latitude=latitude,
                longitude=longitude,
            )
            
            return location_data
            
        except Exception as e:
            self.logger.error(
                "Failed to get vehicle location",
                vehicle_id=vehicle_id,
                error=str(e),
            )
            raise
    
    async def get_driver_hos(self, driver_id: str) -> Dict[str, Any]:
        """Get driver Hours of Service data."""
        try:
            await asyncio.sleep(0.5)
            
            # Generate mock HOS data
            driving_hours_today = random.uniform(0, 11)
            on_duty_hours_today = random.uniform(driving_hours_today, 14)
            driving_hours_week = random.uniform(0, 60)
            
            hos_data = {
                "driverId": driver_id,
                "hos": {
                    "drivingHoursToday": round(driving_hours_today, 2),
                    "onDutyHoursToday": round(on_duty_hours_today, 2),
                    "drivingHoursWeek": round(driving_hours_week, 2),
                    "cycleReset": (datetime.utcnow() - timedelta(days=random.randint(1, 7))).isoformat(),
                    "nextAvailableTime": (datetime.utcnow() + timedelta(hours=random.uniform(0, 8))).isoformat(),
                    "status": random.choice(["driving", "on_duty", "off_duty", "sleeper"]),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            self.logger.debug(
                "Retrieved driver HOS",
                driver_id=driver_id,
                driving_hours_today=driving_hours_today,
            )
            
            return hos_data
            
        except Exception as e:
            self.logger.error(
                "Failed to get driver HOS",
                driver_id=driver_id,
                error=str(e),
            )
            raise
    
    async def get_vehicle_diagnostics(self, vehicle_id: str) -> Dict[str, Any]:
        """Get vehicle diagnostic information."""
        try:
            await asyncio.sleep(0.5)
            
            # Generate mock diagnostic data
            diagnostics = {
                "vehicleId": vehicle_id,
                "diagnostics": {
                    "engine": {
                        "faultCodes": random.choice([], ["P1234", "P5678"]),
                        "checkEngineLight": random.choice([True, False]),
                        "oilPressure": random.uniform(20, 80),
                        "coolantTemp": random.uniform(180, 220),
                    },
                    "tires": {
                        "pressure": [random.uniform(90, 110) for _ in range(18)],
                        "tpmsWarnings": random.choice([], [1, 2, 3]),
                    },
                    "brakes": {
                        "padLife": random.uniform(20, 90),
                        "absWarning": random.choice([True, False]),
                    },
                    "maintenance": {
                        "lastService": (datetime.utcnow() - timedelta(days=random.randint(1, 90))).isoformat(),
                        "nextService": (datetime.utcnow() + timedelta(days=random.randint(1, 60))).isoformat(),
                        "serviceDue": random.choice([True, False]),
                    },
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            self.logger.debug(
                "Retrieved vehicle diagnostics",
                vehicle_id=vehicle_id,
            )
            
            return diagnostics
            
        except Exception as e:
            self.logger.error(
                "Failed to get vehicle diagnostics",
                vehicle_id=vehicle_id,
                error=str(e),
            )
            raise
    
    async def get_fleet_vehicles(self, fleet_id: str = None) -> List[Dict[str, Any]]:
        """Get all vehicles in fleet."""
        try:
            await asyncio.sleep(1.0)
            
            # Generate mock fleet data
            vehicles = []
            for i in range(1, random.randint(5, 15)):
                vehicle = {
                    "id": f"vehicle_{i}",
                    "name": f"Truck {i}",
                    "vin": f"1HGCM82633A00435{i}",
                    "licensePlate": f"ABC-{i:03d}",
                    "make": random.choice(["Freightliner", "Volvo", "Kenworth"]),
                    "model": random.choice(["Cascadia", "VNL", "T680"]),
                    "year": random.randint(2018, 2023),
                    "status": random.choice(["active", "inactive", "maintenance"]),
                    "currentLocation": {
                        "latitude": 40.7128 + random.uniform(-0.5, 0.5),
                        "longitude": -74.0060 + random.uniform(-0.5, 0.5),
                    },
                }
                vehicles.append(vehicle)
            
            self.logger.info(
                "Retrieved fleet vehicles",
                fleet_id=fleet_id,
                vehicle_count=len(vehicles),
            )
            
            return vehicles
            
        except Exception as e:
            self.logger.error(
                "Failed to get fleet vehicles",
                fleet_id=fleet_id,
                error=str(e),
            )
            raise
    
    async def get_fleet_drivers(self, fleet_id: str = None) -> List[Dict[str, Any]]:
        """Get all drivers in fleet."""
        try:
            await asyncio.sleep(1.0)
            
            # Generate mock driver data
            drivers = []
            for i in range(1, random.randint(8, 20)):
                driver = {
                    "id": f"driver_{i}",
                    "name": f"Driver {i}",
                    "employeeId": f"EMP{i:04d}",
                    "cdlNumber": f"CDL{i:08d}",
                    "cdlState": random.choice(["CA", "TX", "FL", "NY"]),
                    "status": random.choice(["active", "off_duty", "driving", "sick"]),
                    "currentVehicle": f"vehicle_{random.randint(1, 10)}" if random.random() > 0.3 else None,
                    "location": {
                        "latitude": 40.7128 + random.uniform(-0.5, 0.5),
                        "longitude": -74.0060 + random.uniform(-0.5, 0.5),
                    } if random.random() > 0.2 else None,
                }
                drivers.append(driver)
            
            self.logger.info(
                "Retrieved fleet drivers",
                fleet_id=fleet_id,
                driver_count=len(drivers),
            )
            
            return drivers
            
        except Exception as e:
            self.logger.error(
                "Failed to get fleet drivers",
                fleet_id=fleet_id,
                error=str(e),
            )
            raise
    
    async def create_geofence(self, geofence_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new geofence."""
        try:
            await asyncio.sleep(0.5)
            
            geofence_id = f"geofence_{int(datetime.utcnow().timestamp())}"
            
            created_geofence = {
                "id": geofence_id,
                "name": geofence_data.get("name", "New Geofence"),
                "geometry": geofence_data.get("geometry", {}),
                "type": geofence_data.get("type", "circle"),
                "createdAt": datetime.utcnow().isoformat(),
            }
            
            self.logger.info(
                "Created geofence",
                geofence_id=geofence_id,
                name=geofence_data.get("name"),
            )
            
            return created_geofence
            
        except Exception as e:
            self.logger.error(
                "Failed to create geofence",
                error=str(e),
            )
            raise
    
    async def get_trip_history(
        self, 
        vehicle_id: str, 
        start_time: datetime, 
        end_time: datetime
    ) -> List[Dict[str, Any]]:
        """Get trip history for a vehicle."""
        try:
            await asyncio.sleep(1.0)
            
            # Generate mock trip data
            trips = []
            current_time = start_time
            
            while current_time < end_time:
                trip_duration = random.uniform(2, 8)  # hours
                trip_end = current_time + timedelta(hours=trip_duration)
                
                if trip_end > end_time:
                    trip_end = end_time
                
                trip = {
                    "id": f"trip_{int(current_time.timestamp())}",
                    "vehicleId": vehicle_id,
                    "startTime": current_time.isoformat(),
                    "endTime": trip_end.isoformat(),
                    "startLocation": {
                        "latitude": 40.7128 + random.uniform(-0.5, 0.5),
                        "longitude": -74.0060 + random.uniform(-0.5, 0.5),
                    },
                    "endLocation": {
                        "latitude": 40.7128 + random.uniform(-0.5, 0.5),
                        "longitude": -74.0060 + random.uniform(-0.5, 0.5),
                    },
                    "distanceMiles": random.uniform(50, 500),
                    "averageSpeedMph": random.uniform(45, 65),
                    "fuelUsedGallons": random.uniform(10, 50),
                }
                trips.append(trip)
                current_time = trip_end + timedelta(hours=random.uniform(1, 6))
            
            self.logger.info(
                "Retrieved trip history",
                vehicle_id=vehicle_id,
                trip_count=len(trips),
                start_time=start_time.isoformat(),
                end_time=end_time.isoformat(),
            )
            
            return trips
            
        except Exception as e:
            self.logger.error(
                "Failed to get trip history",
                vehicle_id=vehicle_id,
                error=str(e),
            )
            raise
