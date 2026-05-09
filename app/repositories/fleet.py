"""
Fleet-specific repositories for operational state management.
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload

from .base import TenantScopedRepository
from app.models import (
    Fleet, Terminal, Truck, TruckStatus, Driver, DriverStatus,
    MaintenanceEvent, Load, Assignment, AssignmentStatus
)
from app.infrastructure.logging import get_logger

logger = get_logger()


class FleetRepository(TenantScopedRepository[Fleet, Dict[str, Any], Dict[str, Any]]):
    """Repository for fleet management."""
    
    async def get_by_code(self, db, code: str) -> Optional[Fleet]:
        """Get fleet by code."""
        return await self.get_by_field(db, "code", code)
    
    async def get_active_fleets(self, db) -> List[Fleet]:
        """Get all active fleets."""
        return await self.get_multi_by_field(db, "status", "active")


class TerminalRepository(TenantScopedRepository[Terminal, Dict[str, Any], Dict[str, Any]]):
    """Repository for terminal management."""
    
    async def get_by_code(self, db, code: str) -> Optional[Terminal]:
        """Get terminal by code."""
        return await self.get_by_field(db, "code", code)
    
    async def get_active_terminals(self, db) -> List[Terminal]:
        """Get all active terminals."""
        return await self.get_multi_by_field(db, "is_active", True)
    
    async def get_terminals_in_radius(
        self, 
        db, 
        latitude: float, 
        longitude: float, 
        radius_miles: float
    ) -> List[Terminal]:
        """Get terminals within a radius of a point."""
        # Simple distance calculation (for production, use PostGIS)
        stmt = select(Terminal).where(
            and_(
                Terminal.tenant_id == self.tenant_id,
                Terminal.is_active == True,
                # Haversine formula approximation
                func.pow(
                    func.radians(Terminal.latitude - latitude), 2
                ) + func.pow(
                    func.radians(Terminal.longitude - longitude) * 
                    func.cos(func.radians(latitude)), 2
                ) <= func.pow(radius_miles / 69.0, 2)
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()


class TruckRepository(TenantScopedRepository[Truck, Dict[str, Any], Dict[str, Any]]):
    """Repository for truck management."""
    
    async def get_by_unit_number(self, db, unit_number: str) -> Optional[Truck]:
        """Get truck by unit number."""
        return await self.get_by_field(db, "unit_number", unit_number)
    
    async def get_available_trucks(self, db) -> List[Truck]:
        """Get all available trucks."""
        return await self.get_multi_by_field(db, "status", TruckStatus.AVAILABLE)
    
    async def get_trucks_by_status(self, db, status: TruckStatus) -> List[Truck]:
        """Get trucks by status."""
        return await self.get_multi_by_field(db, "status", status)
    
    async def get_trucks_needing_maintenance(self, db) -> List[Truck]:
        """Get trucks needing maintenance."""
        now = datetime.utcnow()
        stmt = select(Truck).where(
            and_(
                Truck.tenant_id == self.tenant_id,
                or_(
                    Truck.next_maintenance_date <= now,
                    Truck.current_mileage >= Truck.maintenance_interval_miles
                )
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def update_location(
        self, 
        db, 
        truck_id: UUID, 
        latitude: float, 
        longitude: float, 
        location: str = None
    ) -> Optional[Truck]:
        """Update truck location."""
        try:
            stmt = update(Truck).where(
                and_(
                    Truck.id == truck_id,
                    Truck.tenant_id == self.tenant_id
                )
            ).values(
                current_latitude=latitude,
                current_longitude=longitude,
                current_location=location,
                last_gps_update=datetime.utcnow()
            )
            
            await db.execute(stmt)
            await db.commit()
            
            return await self.get(db, truck_id)
        except Exception as e:
            await db.rollback()
            self.logger.error("Failed to update truck location", error=str(e))
            return None
    
    async def get_trucks_for_load(
        self, 
        db, 
        load_weight: float, 
        required_equipment: str = None,
        hazmat_required: bool = False,
        refrigerated_required: bool = False
    ) -> List[Truck]:
        """Get trucks suitable for a specific load."""
        stmt = select(Truck).where(
            and_(
                Truck.tenant_id == self.tenant_id,
                Truck.status == TruckStatus.AVAILABLE,
                Truck.capacity_weight >= load_weight,
                or_(
                    Truck.hazmat_certified == True,
                    hazmat_required == False
                ),
                or_(
                    Truck.refrigerated == True,
                    refrigerated_required == False
                )
            )
        )
        
        # Add equipment filter if specified
        if required_equipment:
            stmt = stmt.where(Truck.trailer_type == required_equipment)
        
        result = await db.execute(stmt)
        return result.scalars().all()


class DriverRepository(TenantScopedRepository[Driver, Dict[str, Any], Dict[str, Any]]):
    """Repository for driver management."""
    
    async def get_by_employee_id(self, db, employee_id: str) -> Optional[Driver]:
        """Get driver by employee ID."""
        return await self.get_by_field(db, "employee_id", employee_id)
    
    async def get_by_cdl(self, db, cdl_number: str) -> Optional[Driver]:
        """Get driver by CDL number."""
        return await self.get_by_field(db, "cdl_number", cdl_number)
    
    async def get_available_drivers(self, db) -> List[Driver]:
        """Get all available drivers."""
        return await self.get_multi_by_field(db, "status", DriverStatus.AVAILABLE)
    
    async def get_drivers_by_status(self, db, status: DriverStatus) -> List[Driver]:
        """Get drivers by status."""
        return await self.get_multi_by_field(db, "status", status)
    
    async def get_drivers_with_hos_compliance(self, db) -> List[Driver]:
        """Get drivers with HOS compliance."""
        now = datetime.utcnow()
        
        stmt = select(Driver).where(
            and_(
                Driver.tenant_id == self.tenant_id,
                Driver.status == DriverStatus.AVAILABLE,
                or_(
                    Driver.next_available_time <= now,
                    Driver.next_available_time.is_(None)
                ),
                Driver.driving_hours_today < 11.0,  # Federal HOS limit
                Driver.on_duty_hours_today < 14.0
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def update_hos(
        self, 
        db, 
        driver_id: UUID, 
        driving_hours: float, 
        on_duty_hours: float
    ) -> Optional[Driver]:
        """Update driver HOS information."""
        try:
            stmt = update(Driver).where(
                and_(
                    Driver.id == driver_id,
                    Driver.tenant_id == self.tenant_id
                )
            ).values(
                driving_hours_today=driving_hours,
                on_duty_hours_today=on_duty_hours,
                updated_at=datetime.utcnow()
            )
            
            await db.execute(stmt)
            await db.commit()
            
            return await self.get(db, driver_id)
        except Exception as e:
            await db.rollback()
            self.logger.error("Failed to update driver HOS", error=str(e))
            return None
    
    async def get_drivers_for_load(
        self, 
        db, 
        hazmat_required: bool = False,
        doubles_required: bool = False,
        tanker_required: bool = False
    ) -> List[Driver]:
        """Get drivers suitable for a specific load."""
        stmt = select(Driver).where(
            and_(
                Driver.tenant_id == self.tenant_id,
                Driver.status == DriverStatus.AVAILABLE,
                or_(
                    Driver.hazmat_endorsement == True,
                    hazmat_required == False
                ),
                or_(
                    Driver.doubles_endorsement == True,
                    doubles_required == False
                ),
                or_(
                    Driver.tanker_endorsement == True,
                    tanker_required == False
                )
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()


class MaintenanceRepository(TenantScopedRepository[MaintenanceEvent, Dict[str, Any], Dict[str, Any]]):
    """Repository for maintenance events."""
    
    async def get_by_truck(self, db, truck_id: UUID) -> List[MaintenanceEvent]:
        """Get maintenance events for a truck."""
        return await self.get_multi_by_field(db, "truck_id", truck_id)
    
    async def get_pending_maintenance(self, db) -> List[MaintenanceEvent]:
        """Get pending maintenance events."""
        return await self.get_multi_by_field(db, "status", "pending")
    
    async def get_active_maintenance(self, db) -> List[MaintenanceEvent]:
        """Get active maintenance events."""
        return await self.get_multi_by_field(db, "status", "in_progress")
    
    async def get_overdue_maintenance(self, db) -> List[MaintenanceEvent]:
        """Get overdue maintenance events."""
        now = datetime.utcnow()
        stmt = select(MaintenanceEvent).where(
            and_(
                MaintenanceEvent.tenant_id == self.tenant_id,
                MaintenanceEvent.status == "pending",
                MaintenanceEvent.estimated_completion < now
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()


class LoadRepository(TenantScopedRepository[Load, Dict[str, Any], Dict[str, Any]]):
    """Repository for load management."""
    
    async def get_by_load_number(self, db, load_number: str) -> Optional[Load]:
        """Get load by load number."""
        return await self.get_by_field(db, "load_number", load_number)
    
    async def get_unassigned_loads(self, db) -> List[Load]:
        """Get unassigned loads."""
        stmt = select(Load).where(
            and_(
                Load.tenant_id == self.tenant_id,
                Load.status.in_(["confirmed", "assigned"])
            )
        ).outerjoin(Assignment).where(Assignment.id.is_(None))
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def get_urgent_loads(self, db) -> List[Load]:
        """Get urgent loads."""
        now = datetime.utcnow()
        stmt = select(Load).where(
            and_(
                Load.tenant_id == self.tenant_id,
                Load.status.in_(["confirmed", "assigned"]),
                or_(
                    Load.priority.in_(["urgent", "critical"]),
                    Load.pickup_appointment_start <= now + timedelta(hours=24)
                )
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def get_loads_by_status(self, db, status: str) -> List[Load]:
        """Get loads by status."""
        return await self.get_multi_by_field(db, "status", status)


class AssignmentRepository(TenantScopedRepository[Assignment, Dict[str, Any], Dict[str, Any]]):
    """Repository for assignment management."""
    
    async def get_by_assignment_number(self, db, assignment_number: str) -> Optional[Assignment]:
        """Get assignment by assignment number."""
        return await self.get_by_field(db, "assignment_number", assignment_number)
    
    async def get_active_assignments(self, db) -> List[Assignment]:
        """Get active assignments."""
        return await self.get_multi_by_field(db, "status", AssignmentStatus.ACTIVE)
    
    async def get_assignments_by_driver(self, db, driver_id: UUID) -> List[Assignment]:
        """Get assignments for a driver."""
        return await self.get_multi_by_field(db, "driver_id", driver_id)
    
    async def get_assignments_by_truck(self, db, truck_id: UUID) -> List[Assignment]:
        """Get assignments for a truck."""
        return await self.get_multi_by_field(db, "truck_id", truck_id)
    
    async def get_delayed_assignments(self, db) -> List[Assignment]:
        """Get delayed assignments."""
        now = datetime.utcnow()
        stmt = select(Assignment).where(
            and_(
                Assignment.tenant_id == self.tenant_id,
                Assignment.status.in_([AssignmentStatus.ACTIVE, AssignmentStatus.APPROVED]),
                or_(
                    Assignment.estimated_pickup_time < now,
                    Assignment.estimated_delivery_time < now
                )
            )
        )
        
        result = await db.execute(stmt)
        return result.scalars().all()
    
    async def get_pending_approvals(self, db) -> List[Assignment]:
        """Get assignments pending approval."""
        return await self.get_multi_by_field(db, "status", AssignmentStatus.PENDING)
