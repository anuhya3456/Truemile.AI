"""
Fleet service for handling fleet operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.fleet import Fleet, Driver, Truck
from app.schemas.fleet import FleetCreate, FleetUpdate, DriverCreate, DriverUpdate, TruckCreate, TruckUpdate
from app.infrastructure.logging import get_logger

logger = get_logger()


class FleetService:
    """Service for fleet operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    # Fleet operations
    async def create_fleet(self, fleet_data: FleetCreate) -> Fleet:
        """Create a new fleet."""
        try:
            fleet = Fleet(
                name=fleet_data.name,
                code=fleet_data.code,
                description=fleet_data.description,
                max_driving_hours_per_day=fleet_data.max_driving_hours_per_day,
                max_on_duty_hours_per_day=fleet_data.max_on_duty_hours_per_day,
                max_driving_hours_per_week=fleet_data.max_driving_hours_per_week,
                optimization_enabled=fleet_data.optimization_enabled,
                auto_reoptimize=fleet_data.auto_reoptimize,
                reoptimize_interval_minutes=fleet_data.reoptimize_interval_minutes,
                status="active",
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(fleet)
            await self.db.flush()
            
            self.logger.info("Fleet created", fleet_id=fleet.id, fleet_code=fleet.code)
            
            return fleet
            
        except Exception as e:
            self.logger.error("Failed to create fleet", error=str(e))
            raise
    
    async def get_fleet(self, fleet_id: str) -> Optional[Fleet]:
        """Get fleet by ID."""
        try:
            stmt = select(Fleet).where(
                and_(
                    Fleet.id == fleet_id,
                    Fleet.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            fleet = result.scalar_one_or_none()
            
            return fleet
            
        except Exception as e:
            self.logger.error("Failed to get fleet", fleet_id=fleet_id, error=str(e))
            raise
    
    async def list_fleets(
        self,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Fleet], int]:
        """List fleets with filtering."""
        try:
            conditions = [Fleet.tenant_id == self.tenant_id]
            
            if status:
                conditions.append(Fleet.status == status)
            
            # Get total count
            count_stmt = select(func.count(Fleet.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get fleets
            stmt = (
                select(Fleet)
                .where(and_(*conditions))
                .order_by(Fleet.created_at)
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            fleets = result.scalars().all()
            
            return list(fleets), total_count
            
        except Exception as e:
            self.logger.error("Failed to list fleets", error=str(e))
            raise
    
    async def update_fleet(self, fleet_id: str, fleet_update: FleetUpdate) -> Optional[Fleet]:
        """Update fleet."""
        try:
            stmt = select(Fleet).where(
                and_(
                    Fleet.id == fleet_id,
                    Fleet.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            fleet = result.scalar_one_or_none()
            
            if fleet:
                # Update fields
                if fleet_update.name is not None:
                    fleet.name = fleet_update.name
                if fleet_update.description is not None:
                    fleet.description = fleet_update.description
                if fleet_update.max_driving_hours_per_day is not None:
                    fleet.max_driving_hours_per_day = fleet_update.max_driving_hours_per_day
                if fleet_update.max_on_duty_hours_per_day is not None:
                    fleet.max_on_duty_hours_per_day = fleet_update.max_on_duty_hours_per_day
                if fleet_update.max_driving_hours_per_week is not None:
                    fleet.max_driving_hours_per_week = fleet_update.max_driving_hours_per_week
                if fleet_update.optimization_enabled is not None:
                    fleet.optimization_enabled = fleet_update.optimization_enabled
                if fleet_update.auto_reoptimize is not None:
                    fleet.auto_reoptimize = fleet_update.auto_reoptimize
                if fleet_update.reoptimize_interval_minutes is not None:
                    fleet.reoptimize_interval_minutes = fleet_update.reoptimize_interval_minutes
                
                fleet.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Fleet updated", fleet_id=fleet_id)
            
            return fleet
            
        except Exception as e:
            self.logger.error("Failed to update fleet", fleet_id=fleet_id, error=str(e))
            raise
    
    # Driver operations
    async def create_driver(self, fleet_id: str, driver_data: DriverCreate) -> Driver:
        """Create a new driver."""
        try:
            driver = Driver(
                fleet_id=fleet_id,
                employee_id=driver_data.employee_id,
                first_name=driver_data.first_name,
                last_name=driver_data.last_name,
                phone=driver_data.phone,
                email=driver_data.email,
                cdl_number=driver_data.cdl_number,
                cdl_state=driver_data.cdl_state,
                hazmat_endorsement=driver_data.hazmat_endorsement,
                doubles_endorsement=driver_data.doubles_endorsement,
                tanker_endorsement=driver_data.tanker_endorsement,
                home_terminal_id=driver_data.home_terminal_id,
                status="available",
                available=True,
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(driver)
            await self.db.flush()
            
            self.logger.info("Driver created", driver_id=driver.id, employee_id=driver_data.employee_id)
            
            return driver
            
        except Exception as e:
            self.logger.error("Failed to create driver", error=str(e))
            raise
    
    async def get_driver(self, fleet_id: str, driver_id: str) -> Optional[Driver]:
        """Get driver by ID."""
        try:
            stmt = select(Driver).where(
                and_(
                    Driver.id == driver_id,
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            driver = result.scalar_one_or_none()
            
            return driver
            
        except Exception as e:
            self.logger.error("Failed to get driver", driver_id=driver_id, error=str(e))
            raise
    
    async def list_drivers(
        self,
        fleet_id: str,
        status: Optional[str] = None,
        available: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Driver], int]:
        """List drivers with filtering."""
        try:
            conditions = [
                Driver.fleet_id == fleet_id,
                Driver.tenant_id == self.tenant_id
            ]
            
            if status:
                conditions.append(Driver.status == status)
            
            if available is not None:
                conditions.append(Driver.available == available)
            
            # Get total count
            count_stmt = select(func.count(Driver.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get drivers
            stmt = (
                select(Driver)
                .where(and_(*conditions))
                .order_by(Driver.created_at)
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            drivers = result.scalars().all()
            
            return list(drivers), total_count
            
        except Exception as e:
            self.logger.error("Failed to list drivers", fleet_id=fleet_id, error=str(e))
            raise
    
    async def update_driver(self, fleet_id: str, driver_id: str, driver_update: DriverUpdate) -> Optional[Driver]:
        """Update driver."""
        try:
            stmt = select(Driver).where(
                and_(
                    Driver.id == driver_id,
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            driver = result.scalar_one_or_none()
            
            if driver:
                # Update fields
                if driver_update.first_name is not None:
                    driver.first_name = driver_update.first_name
                if driver_update.last_name is not None:
                    driver.last_name = driver_update.last_name
                if driver_update.phone is not None:
                    driver.phone = driver_update.phone
                if driver_update.email is not None:
                    driver.email = driver_update.email
                if driver_update.hazmat_endorsement is not None:
                    driver.hazmat_endorsement = driver_update.hazmat_endorsement
                if driver_update.doubles_endorsement is not None:
                    driver.doubles_endorsement = driver_update.doubles_endorsement
                if driver_update.tanker_endorsement is not None:
                    driver.tanker_endorsement = driver_update.tanker_endorsement
                if driver_update.status is not None:
                    driver.status = driver_update.status
                    driver.available = driver_update.status == "available"
                
                driver.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Driver updated", driver_id=driver_id)
            
            return driver
            
        except Exception as e:
            self.logger.error("Failed to update driver", driver_id=driver_id, error=str(e))
            raise
    
    # Truck operations
    async def create_truck(self, fleet_id: str, truck_data: TruckCreate) -> Truck:
        """Create a new truck."""
        try:
            truck = Truck(
                fleet_id=fleet_id,
                unit_number=truck_data.unit_number,
                license_plate=truck_data.license_plate,
                vin=truck_data.vin,
                make=truck_data.make,
                model=truck_data.model,
                year=truck_data.year,
                capacity_weight=truck_data.capacity_weight,
                trailer_type=truck_data.trailer_type,
                hazmat_certified=truck_data.hazmat_certified,
                refrigerated=truck_data.refrigerated,
                home_terminal_id=truck_data.home_terminal_id,
                status="available",
                available=True,
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(truck)
            await self.db.flush()
            
            self.logger.info("Truck created", truck_id=truck.id, unit_number=truck_data.unit_number)
            
            return truck
            
        except Exception as e:
            self.logger.error("Failed to create truck", error=str(e))
            raise
    
    async def get_truck(self, fleet_id: str, truck_id: str) -> Optional[Truck]:
        """Get truck by ID."""
        try:
            stmt = select(Truck).where(
                and_(
                    Truck.id == truck_id,
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            truck = result.scalar_one_or_none()
            
            return truck
            
        except Exception as e:
            self.logger.error("Failed to get truck", truck_id=truck_id, error=str(e))
            raise
    
    async def list_trucks(
        self,
        fleet_id: str,
        status: Optional[str] = None,
        available: Optional[bool] = None,
        truck_type: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Truck], int]:
        """List trucks with filtering."""
        try:
            conditions = [
                Truck.fleet_id == fleet_id,
                Truck.tenant_id == self.tenant_id
            ]
            
            if status:
                conditions.append(Truck.status == status)
            
            if available is not None:
                conditions.append(Truck.available == available)
            
            if truck_type:
                conditions.append(Truck.trailer_type == truck_type)
            
            # Get total count
            count_stmt = select(func.count(Truck.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get trucks
            stmt = (
                select(Truck)
                .where(and_(*conditions))
                .order_by(Truck.created_at)
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            trucks = result.scalars().all()
            
            return list(trucks), total_count
            
        except Exception as e:
            self.logger.error("Failed to list trucks", fleet_id=fleet_id, error=str(e))
            raise
    
    async def update_truck(self, fleet_id: str, truck_id: str, truck_update: TruckUpdate) -> Optional[Truck]:
        """Update truck."""
        try:
            stmt = select(Truck).where(
                and_(
                    Truck.id == truck_id,
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            truck = result.scalar_one_or_none()
            
            if truck:
                # Update fields
                if truck_update.license_plate is not None:
                    truck.license_plate = truck_update.license_plate
                if truck_update.capacity_weight is not None:
                    truck.capacity_weight = truck_update.capacity_weight
                if truck_update.trailer_type is not None:
                    truck.trailer_type = truck_update.trailer_type
                if truck_update.hazmat_certified is not None:
                    truck.hazmat_certified = truck_update.hazmat_certified
                if truck_update.refrigerated is not None:
                    truck.refrigerated = truck_update.refrigerated
                if truck_update.status is not None:
                    truck.status = truck_update.status
                    truck.available = truck_update.status == "available"
                
                truck.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Truck updated", truck_id=truck_id)
            
            return truck
            
        except Exception as e:
            self.logger.error("Failed to update truck", truck_id=truck_id, error=str(e))
            raise
    
    # Fleet statistics
    async def get_fleet_stats(self, fleet_id: str) -> Dict[str, Any]:
        """Get fleet statistics."""
        try:
            # Get fleet
            fleet = await self.get_fleet(fleet_id)
            if not fleet:
                raise ValueError("Fleet not found")
            
            # Get total trucks
            truck_count_stmt = select(func.count(Truck.id)).where(
                and_(
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id
                )
            )
            truck_count_result = await self.db.execute(truck_count_stmt)
            total_trucks = truck_count_result.scalar()
            
            # Get available trucks
            available_truck_stmt = select(func.count(Truck.id)).where(
                and_(
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id,
                    Truck.available == True
                )
            )
            available_truck_result = await self.db.execute(available_truck_stmt)
            available_trucks = available_truck_result.scalar()
            
            # Get total drivers
            driver_count_stmt = select(func.count(Driver.id)).where(
                and_(
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id
                )
            )
            driver_count_result = await self.db.execute(driver_count_stmt)
            total_drivers = driver_count_result.scalar()
            
            # Get available drivers
            available_driver_stmt = select(func.count(Driver.id)).where(
                and_(
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id,
                    Driver.available == True
                )
            )
            available_driver_result = await self.db.execute(available_driver_stmt)
            available_drivers = available_driver_result.scalar()
            
            # Calculate utilization rate
            utilization_rate = 0.0
            if total_trucks > 0:
                utilization_rate = ((total_trucks - available_trucks) / total_trucks) * 100
            
            # Mock on-time performance (would be calculated from actual assignments)
            on_time_performance = 92.5
            
            # Mock active assignments (would be calculated from assignment table)
            active_assignments = total_trucks - available_trucks
            
            return {
                "total_trucks": total_trucks,
                "available_trucks": available_trucks,
                "total_drivers": total_drivers,
                "available_drivers": available_drivers,
                "active_assignments": active_assignments,
                "utilization_rate": utilization_rate,
                "on_time_performance": on_time_performance
            }
            
        except Exception as e:
            self.logger.error("Failed to get fleet stats", fleet_id=fleet_id, error=str(e))
            raise
    
    async def get_fleet_schedule(
        self,
        fleet_id: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get fleet schedule."""
        try:
            # This would return actual schedule data from assignments
            # For now, return mock data
            schedule_items = [
                {
                    "assignment_id": "assignment_1",
                    "driver_name": "John Doe",
                    "truck_unit": "TRK001",
                    "load_number": "LD001234",
                    "origin": "Chicago, IL",
                    "destination": "Boston, MA",
                    "pickup_time": from_date or datetime.utcnow(),
                    "delivery_time": (from_date or datetime.utcnow()) + timedelta(hours=24),
                    "status": "in_transit"
                }
            ]
            
            return {
                "schedule_items": schedule_items
            }
            
        except Exception as e:
            self.logger.error("Failed to get fleet schedule", fleet_id=fleet_id, error=str(e))
            raise
