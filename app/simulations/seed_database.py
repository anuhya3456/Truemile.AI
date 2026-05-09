"""
Database seeding script for TrueMile Fleet Optimization System.
"""
import asyncio
import random
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_async_session, init_db
from app.infrastructure.logging import get_logger

# Import models
from app.models.fleet import Fleet, Terminal, Truck, Driver, TruckStatus, DriverStatus, FleetStatus
from app.models.operations import Load, LoadStatus, LoadPriority, Assignment, AssignmentStatus
from app.models.workflows import Event, EventType

logger = get_logger()


class DatabaseSeeder:
    """Database seeder for realistic fleet data."""
    
    def __init__(self):
        self.logger = logger.bind(component="database_seeder")
        self.fleet_id = None
        self.terminals = []
        self.trucks = []
        self.drivers = []
        self.loads = []
        self.assignments = []
    
    async def seed_all(self):
        """Seed all data in the correct order."""
        
        self.logger.info("Starting database seeding")
        
        async with get_async_session() as db:
            try:
                # Create fleet
                await self._create_fleet(db)
                
                # Create terminals
                await self._create_terminals(db)
                
                # Create trucks
                await self._create_trucks(db)
                
                # Create drivers
                await self._create_drivers(db)
                
                # Create loads
                await self._create_loads(db)
                
                # Create assignments
                await self._create_assignments(db)
                
                # Create sample events
                await self._create_events(db)
                
                await db.commit()
                self.logger.info("Database seeding completed successfully")
                
            except Exception as e:
                await db.rollback()
                self.logger.error("Database seeding failed", error=str(e))
                raise
    
    async def _create_fleet(self, db: AsyncSession):
        """Create main fleet."""
        
        fleet = Fleet(
            tenant_id="default",
            name="TrueMile Fleet Operations",
            code="TM001",
            status=FleetStatus.ACTIVE,
            description="Main fleet for TrueMile optimization system",
            max_driving_hours_per_day=11.0,
            max_on_duty_hours_per_day=14.0,
            max_driving_hours_per_week=60.0,
            min_break_minutes=30,
            optimization_enabled=True,
            auto_reoptimize=True,
            reoptimize_interval_minutes=60,
            created_by="system",
        )
        
        db.add(fleet)
        await db.flush()
        self.fleet_id = fleet.id
        
        self.logger.info("Fleet created", fleet_id=str(self.fleet_id))
    
    async def _create_terminals(self, db: AsyncSession):
        """Create terminal locations."""
        
        terminal_data = [
            {
                "name": "Chicago Hub",
                "code": "ORD",
                "address": "1234 Logistics Blvd",
                "city": "Chicago",
                "state": "IL",
                "zip_code": "60601",
                "latitude": 41.8781,
                "longitude": -87.6298,
                "timezone": "America/Chicago",
                "capacity": 50,
                "contact_phone": "312-555-0101",
                "contact_email": "chicago@truemile.com",
            },
            {
                "name": "Dallas Terminal",
                "code": "DFW",
                "address": "5678 Freight Way",
                "city": "Dallas",
                "state": "TX",
                "zip_code": "75201",
                "latitude": 32.7767,
                "longitude": -96.7970,
                "timezone": "America/Chicago",
                "capacity": 35,
                "contact_phone": "214-555-0102",
                "contact_email": "dallas@truemile.com",
            },
            {
                "name": "Atlanta Distribution Center",
                "code": "ATL",
                "address": "9012 Shipping Ave",
                "city": "Atlanta",
                "state": "GA",
                "zip_code": "30301",
                "latitude": 33.7490,
                "longitude": -84.3880,
                "timezone": "America/New_York",
                "capacity": 40,
                "contact_phone": "404-555-0103",
                "contact_email": "atlanta@truemile.com",
            },
            {
                "name": "Phoenix Hub",
                "code": "PHX",
                "address": "3456 Desert Road",
                "city": "Phoenix",
                "state": "AZ",
                "zip_code": "85001",
                "latitude": 33.4484,
                "longitude": -112.0740,
                "timezone": "America/Phoenix",
                "capacity": 30,
                "contact_phone": "602-555-0104",
                "contact_email": "phoenix@truemile.com",
            },
            {
                "name": "Denver Terminal",
                "code": "DEN",
                "address": "7890 Mountain View Dr",
                "city": "Denver",
                "state": "CO",
                "zip_code": "80201",
                "latitude": 39.7392,
                "longitude": -104.9903,
                "timezone": "America/Denver",
                "capacity": 25,
                "contact_phone": "303-555-0105",
                "contact_email": "denver@truemile.com",
            }
        ]
        
        for data in terminal_data:
            terminal = Terminal(
                tenant_id="default",
                fleet_id=self.fleet_id,
                created_by="system",
                **data
            )
            db.add(terminal)
            self.terminals.append(terminal)
        
        await db.flush()
        self.logger.info("Terminals created", count=len(self.terminals))
    
    async def _create_trucks(self, db: AsyncSession):
        """Create truck fleet."""
        
        truck_specs = [
            {"make": "Freightliner", "model": "Cascadia", "year": 2022},
            {"make": "Volvo", "model": "VNL", "year": 2021},
            {"make": "Kenworth", "model": "T680", "year": 2023},
            {"make": "Peterbilt", "model": "579", "year": 2022},
            {"make": "International", "model": "LoneStar", "year": 2021},
        ]
        
        status_distribution = [
            TruckStatus.AVAILABLE,
            TruckStatus.IN_TRANSIT,
            TruckStatus.LOADING,
            TruckStatus.UNLOADING,
            TruckStatus.MAINTENANCE,
            TruckStatus.OUT_OF_SERVICE,
        ]
        
        for i in range(50):  # Create 50 trucks
            spec = random.choice(truck_specs)
            terminal = random.choice(self.terminals)
            
            # Generate realistic status distribution
            if i < 20:  # 40% available
                status = TruckStatus.AVAILABLE
            elif i < 35:  # 30% in transit
                status = TruckStatus.IN_TRANSIT
            elif i < 40:  # 10% loading/unloading
                status = random.choice([TruckStatus.LOADING, TruckStatus.UNLOADING])
            elif i < 45:  # 10% maintenance
                status = TruckStatus.MAINTENANCE
            else:  # 10% out of service
                status = TruckStatus.OUT_OF_SERVICE
            
            truck = Truck(
                tenant_id="default",
                fleet_id=self.fleet_id,
                home_terminal_id=terminal.id,
                unit_number=f"TRK{i+1:03d}",
                license_plate=f"ABC{i+1:04d}",
                vin=f"1FT{random.randint(100000, 999999)}",
                make=spec["make"],
                model=spec["model"],
                year=spec["year"],
                status=status,
                current_latitude=terminal.latitude + random.uniform(-0.1, 0.1) if status == TruckStatus.AVAILABLE else None,
                current_longitude=terminal.longitude + random.uniform(-0.1, 0.1) if status == TruckStatus.AVAILABLE else None,
                current_location=f"{terminal.city}, {terminal.state}" if status == TruckStatus.AVAILABLE else None,
                last_gps_update=datetime.utcnow() if status == TruckStatus.AVAILABLE else None,
                capacity_weight=random.uniform(40000, 50000),
                capacity_volume=random.uniform(3000, 4000),
                trailer_type=random.choice(["dry_van", "reefer", "flatbed", "tanker"]),
                hazmat_certified=random.choice([True, False]),
                refrigerated=random.choice([True, False]),
                last_maintenance_date=datetime.utcnow() - timedelta(days=random.randint(1, 90)),
                next_maintenance_date=datetime.utcnow() + timedelta(days=random.randint(1, 60)),
                maintenance_interval_miles=random.randint(10000, 15000),
                current_mileage=random.randint(50000, 300000),
                fuel_level=random.uniform(20, 95) if status == TruckStatus.AVAILABLE else None,
                engine_hours=random.uniform(1000, 10000),
                created_by="system",
            )
            
            db.add(truck)
            self.trucks.append(truck)
        
        await db.flush()
        self.logger.info("Trucks created", count=len(self.trucks))
    
    async def _create_drivers(self, db: AsyncSession):
        """Create driver pool."""
        
        first_names = ["James", "Michael", "Robert", "John", "David", "William", "Richard", "Joseph", "Thomas", "Charles"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
        
        status_distribution = [
            DriverStatus.AVAILABLE,
            DriverStatus.DRIVING,
            DriverStatus.ON_DUTY,
            DriverStatus.OFF_DUTY,
            DriverStatus.SICK,
            DriverStatus.VACATION,
        ]
        
        for i in range(45):  # Create 45 drivers
            terminal = random.choice(self.terminals)
            
            # Generate realistic status distribution
            if i < 18:  # 40% available
                status = DriverStatus.AVAILABLE
            elif i < 32:  # 31% driving
                status = DriverStatus.DRIVING
            elif i < 36:  # 9% on duty
                status = DriverStatus.ON_DUTY
            elif i < 38:  # 4% off duty
                status = DriverStatus.OFF_DUTY
            elif i < 40:  # 4% sick
                status = DriverStatus.SICK
            else:  # 12% vacation
                status = DriverStatus.VACATION
            
            driver = Driver(
                tenant_id="default",
                fleet_id=self.fleet_id,
                home_terminal_id=terminal.id,
                employee_id=f"EMP{i+1:04d}",
                first_name=random.choice(first_names),
                last_name=random.choice(last_names),
                phone=f"{random.randint(200, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
                email=f"driver{i+1:03d}@truemile.com",
                cdl_number=f"CDL{random.randint(10000000, 99999999)}",
                cdl_state=random.choice(["CA", "TX", "FL", "NY", "IL", "GA"]),
                cdl_class=random.choice(["A", "B"]),
                cdl_expiration=datetime.utcnow() + timedelta(days=random.randint(30, 365)),
                hazmat_endorsement=random.choice([True, False]),
                doubles_endorsement=random.choice([True, False]),
                tanker_endorsement=random.choice([True, False]),
                status=status,
                current_latitude=terminal.latitude + random.uniform(-0.1, 0.1) if status == DriverStatus.AVAILABLE else None,
                current_longitude=terminal.longitude + random.uniform(-0.1, 0.1) if status == DriverStatus.AVAILABLE else None,
                current_location=f"{terminal.city}, {terminal.state}" if status == DriverStatus.AVAILABLE else None,
                driving_hours_today=random.uniform(0, 11) if status != DriverStatus.AVAILABLE else 0,
                on_duty_hours_today=random.uniform(0, 14) if status != DriverStatus.AVAILABLE else 0,
                driving_hours_week=random.uniform(0, 60),
                last_cycle_reset=datetime.utcnow() - timedelta(days=random.randint(1, 7)),
                next_available_time=datetime.utcnow() + timedelta(hours=random.uniform(0, 8)) if status != DriverStatus.AVAILABLE else None,
                home_terminal_preference=random.choice([True, False]),
                max_consecutive_days=random.randint(5, 14),
                preferred_routes=random.choice([["interstate", "regional"], None]),
                on_time_percentage=random.uniform(85, 99),
                average_mpg=random.uniform(5.5, 8.5),
                safety_score=random.uniform(85, 100),
                created_by="system",
            )
            
            db.add(driver)
            self.drivers.append(driver)
        
        await db.flush()
        self.logger.info("Drivers created", count=len(self.drivers))
    
    async def _create_loads(self, db: AsyncSession):
        """Create load orders."""
        
        cities = [
            ("New York", "NY", 40.7128, -74.0060),
            ("Los Angeles", "CA", 34.0522, -118.2437),
            ("Chicago", "IL", 41.8781, -87.6298),
            ("Houston", "TX", 29.7604, -95.3698),
            ("Phoenix", "AZ", 33.4484, -112.0740),
            ("Philadelphia", "PA", 39.9526, -75.1652),
            ("San Antonio", "TX", 29.4241, -98.4936),
            ("San Diego", "CA", 32.7157, -117.1611),
            ("Dallas", "TX", 32.7767, -96.7970),
            ("San Jose", "CA", 37.3382, -121.8863),
        ]
        
        commodities = ["Electronics", "Food Products", "Machinery", "Textiles", "Automotive Parts", "Chemicals", "Paper Products"]
        customers = ["Acme Corp", "Global Industries", "Tech Solutions", "Logistics Plus", "Freight Masters"]
        
        for i in range(100):  # Create 100 loads
            origin_city, origin_state, origin_lat, origin_lng = random.choice(cities)
            dest_city, dest_state, dest_lat, dest_lng = random.choice([c for c in cities if c != (origin_city, origin_state, origin_lat, origin_lng)])
            
            # Calculate realistic distance and revenue
            distance = self._calculate_distance(origin_lat, origin_lng, dest_lat, dest_lng)
            revenue = distance * random.uniform(2.0, 4.5)  # $2-4.50 per mile
            
            # Generate load status distribution
            status_weights = [
                (LoadStatus.DRAFT, 5),
                (LoadStatus.CONFIRMED, 20),
                (LoadStatus.ASSIGNED, 30),
                (LoadStatus.IN_TRANSIT, 25),
                (LoadStatus.DELIVERED, 15),
                (LoadStatus.CANCELLED, 5),
            ]
            status = random.choices([s for s, _ in status_weights], weights=[w for _, w in status_weights])[0]
            
            priority_weights = [
                (LoadPriority.LOW, 30),
                (LoadPriority.NORMAL, 50),
                (LoadPriority.HIGH, 15),
                (LoadPriority.URGENT, 4),
                (LoadPriority.CRITICAL, 1),
            ]
            priority = random.choices([p for p, _ in priority_weights], weights=[w for _, w in priority_weights])[0]
            
            load = Load(
                tenant_id="default",
                fleet_id=self.fleet_id,
                origin_terminal_id=random.choice(self.terminals).id,
                destination_terminal_id=random.choice(self.terminals).id,
                load_number=f"LD{int(datetime.utcnow().timestamp()) + i:06d}",
                reference_number=f"REF{i+1:04d}",
                broker_load_id=f"BR{i+1:05d}" if random.random() > 0.7 else None,
                customer_name=random.choice(customers),
                broker_name=f"Broker {random.randint(1, 20)}" if random.random() > 0.7 else None,
                origin_address=f"{random.randint(100, 999)} Main St",
                origin_city=origin_city,
                origin_state=origin_state,
                origin_zip=f"{random.randint(10000, 99999)}",
                origin_latitude=origin_lat,
                origin_longitude=origin_lng,
                destination_address=f"{random.randint(100, 999)} Commerce Ave",
                destination_city=dest_city,
                destination_state=dest_state,
                destination_zip=f"{random.randint(10000, 99999)}",
                destination_latitude=dest_lat,
                destination_longitude=dest_lng,
                weight=random.uniform(1000, 45000),
                volume=random.uniform(500, 4000),
                pieces=random.randint(1, 50),
                commodity_type=random.choice(commodities),
                hazardous_material=random.choice([True, False]),
                temperature_controlled=random.choice([True, False]),
                required_equipment=random.choice(["dry_van", "reefer", "flatbed", "tanker"]),
                status=status,
                priority=priority,
                pickup_appointment_start=datetime.utcnow() + timedelta(hours=random.randint(2, 48)),
                pickup_appointment_end=datetime.utcnow() + timedelta(hours=random.randint(4, 72)),
                delivery_appointment_start=datetime.utcnow() + timedelta(hours=random.randint(24, 96)),
                delivery_appointment_end=datetime.utcnow() + timedelta(hours=random.randint(26, 120)),
                revenue=revenue,
                rate_per_mile=revenue / distance,
                estimated_miles=distance,
                special_instructions=random.choice([], ["Handle with care", "Refrigeration required", "Hazmat protocol"]),
                delivery_requirements=random.choice([], ["Appointment required", "Lift gate needed", "Early delivery acceptable"]),
                created_by="system",
            )
            
            db.add(load)
            self.loads.append(load)
        
        await db.flush()
        self.logger.info("Loads created", count=len(self.loads))
    
    async def _create_assignments(self, db: AsyncSession):
        """Create driver-truck-load assignments."""
        
        # Only assign confirmed or assigned loads
        assignable_loads = [load for load in self.loads if load.status in [LoadStatus.CONFIRMED, LoadStatus.ASSIGNED]]
        available_trucks = [truck for truck in self.trucks if truck.status == TruckStatus.AVAILABLE]
        available_drivers = [driver for driver in self.drivers if driver.status == DriverStatus.AVAILABLE]
        
        assignment_count = min(len(assignable_loads), len(available_trucks), len(available_drivers))
        
        for i in range(assignment_count):
            load = assignable_loads[i]
            truck = available_trucks[i] if i < len(available_trucks) else random.choice(available_trucks)
            driver = available_drivers[i] if i < len(available_drivers) else random.choice(available_drivers)
            
            # Generate assignment status
            if load.status == LoadStatus.ASSIGNED:
                status = random.choice([AssignmentStatus.PENDING, AssignmentStatus.APPROVED, AssignmentStatus.ACTIVE])
            else:
                status = AssignmentStatus.PENDING
            
            assignment = Assignment(
                tenant_id="default",
                fleet_id=self.fleet_id,
                load_id=load.id,
                driver_id=driver.id,
                truck_id=truck.id,
                assignment_number=f"AS{int(datetime.utcnow().timestamp()) + i:06d}",
                status=status,
                assigned_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24)),
                approved_at=datetime.utcnow() - timedelta(hours=random.randint(0, 12)) if status != AssignmentStatus.PENDING else None,
                started_at=datetime.utcnow() - timedelta(hours=random.randint(0, 6)) if status == AssignmentStatus.ACTIVE else None,
                estimated_pickup_time=load.pickup_appointment_start,
                estimated_delivery_time=load.delivery_appointment_start,
                actual_pickup_time=datetime.utcnow() - timedelta(hours=random.randint(1, 4)) if status == AssignmentStatus.ACTIVE else None,
                planned_route=self._generate_route(load),
                route_miles=load.estimated_miles,
                estimated_duration_hours=load.estimated_miles / 60.0,  # Assume 60 mph average
                on_time_pickup=random.choice([True, False]) if status == AssignmentStatus.ACTIVE else None,
                on_time_delivery=random.choice([True, False]) if status == AssignmentStatus.ACTIVE else None,
                delay_minutes=random.randint(0, 120) if status == AssignmentStatus.ACTIVE else 0,
                driver_pay=random.uniform(200, 800),
                fuel_cost=random.uniform(50, 300),
                assignment_notes=random.choice([], ["Customer requested early delivery", "Special handling required", "Driver prefers overnight routes"]),
                created_by="system",
            )
            
            db.add(assignment)
            self.assignments.append(assignment)
            
            # Update load status
            if status != AssignmentStatus.PENDING:
                load.status = LoadStatus.ASSIGNED
        
        await db.flush()
        self.logger.info("Assignments created", count=len(self.assignments))
    
    async def _create_events(self, db: AsyncSession):
        """Create sample events for demonstration."""
        
        event_types = [
            EventType.TRUCK_BREAKDOWN,
            EventType.DRIVER_UNAVAILABLE,
            EventType.LOAD_CREATED,
            EventType.DELAY_DETECTED,
            EventType.OPTIMIZATION_REQUESTED,
            EventType.HOS_VIOLATION_RISK,
            EventType.MAINTENANCE_DUE,
        ]
        
        for i in range(50):  # Create 50 sample events
            event_type = random.choice(event_types)
            
            # Generate event data based on type
            if event_type == EventType.TRUCK_BREAKDOWN:
                entity_id = random.choice(self.trucks).id if self.trucks else f"truck_{random.randint(1, 50)}"
                entity_type = "truck"
                event_data = {
                    "breakdown_type": random.choice(["engine_failure", "tire_blowout", "transmission_issue"]),
                    "severity": random.choice(["low", "medium", "high", "critical"]),
                    "location": {
                        "city": random.choice(["Chicago", "Dallas", "Atlanta"]),
                        "state": random.choice(["IL", "TX", "GA"])
                    }
                }
            elif event_type == EventType.DRIVER_UNAVAILABLE:
                entity_id = random.choice(self.drivers).id if self.drivers else f"driver_{random.randint(1, 45)}"
                entity_type = "driver"
                event_data = {
                    "unavailability_type": random.choice(["sickness", "vacation", "emergency"]),
                    "duration_hours": random.randint(4, 72)
                }
            elif event_type == EventType.LOAD_CREATED:
                entity_id = random.choice(self.loads).id if self.loads else f"load_{random.randint(1, 100)}"
                entity_type = "load"
                event_data = {
                    "load_priority": random.choice(["low", "normal", "high", "urgent"]),
                    "customer": random.choice(["Acme Corp", "Global Industries", "Tech Solutions"])
                }
            else:
                entity_id = f"entity_{random.randint(1, 100)}"
                entity_type = "system"
                event_data = {
                    "description": f"Sample {event_type.value} event",
                    "severity": random.choice(["low", "medium", "high"])
                }
            
            event = Event(
                tenant_id="default",
                event_id=f"event_{int(datetime.utcnow().timestamp()) + i}",
                event_type=event_type,
                source="seed_script",
                entity_type=entity_type,
                entity_id=str(entity_id),
                event_data=event_data,
                processed_at=datetime.utcnow() if random.random() > 0.3 else None,
                processing_status=random.choice(["pending", "processing", "completed", "failed"]),
                processing_attempts=random.randint(0, 3),
                correlation_id=str(uuid4()),
                version="1.0",
                created_by="system",
            )
            
            db.add(event)
        
        await db.flush()
        self.logger.info("Events created", count=50)
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points."""
        import math
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (
            math.sin(dlat / 2) ** 2 +
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        )
        
        c = 2 * math.asin(math.sqrt(a))
        r = 3956  # Earth's radius in miles
        
        return c * r
    
    def _generate_route(self, load: Load) -> dict:
        """Generate a simple route for a load."""
        return {
            "waypoints": [
                {
                    "latitude": load.origin_latitude,
                    "longitude": load.origin_longitude,
                    "location": f"{load.origin_city}, {load.origin_state}",
                    "type": "pickup"
                },
                {
                    "latitude": (load.origin_latitude + load.destination_latitude) / 2,
                    "longitude": (load.origin_longitude + load.destination_longitude) / 2,
                    "location": "Midpoint",
                    "type": "transit"
                },
                {
                    "latitude": load.destination_latitude,
                    "longitude": load.destination_longitude,
                    "location": f"{load.destination_city}, {load.destination_state}",
                    "type": "delivery"
                }
            ],
            "total_distance_miles": load.estimated_miles,
            "estimated_duration_hours": load.estimated_miles / 60.0
        }


async def main():
    """Main seeding function."""
    
    logger.info("Starting database seeding process")
    
    # Initialize database
    await init_db()
    
    # Run seeder
    seeder = DatabaseSeeder()
    await seeder.seed_all()
    
    logger.info("Database seeding completed successfully")


if __name__ == "__main__":
    asyncio.run(main())
