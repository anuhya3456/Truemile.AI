"""
Load service for handling load operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.operations import Load, Assignment
from app.schemas.loads import LoadCreate, LoadUpdate, AssignmentCreate, AssignmentUpdate
from app.infrastructure.logging import get_logger

logger = get_logger()


class LoadService:
    """Service for load operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    # Load operations
    async def create_load(self, load_data: LoadCreate) -> Load:
        """Create a new load."""
        try:
            load = Load(
                load_number=load_data.load_number,
                customer_name=load_data.customer_name,
                origin_address=load_data.origin_address,
                origin_city=load_data.origin_city,
                origin_state=load_data.origin_state,
                origin_zip=load_data.origin_zip,
                origin_latitude=load_data.origin_latitude,
                origin_longitude=load_data.origin_longitude,
                destination_address=load_data.destination_address,
                destination_city=load_data.destination_city,
                destination_state=load_data.destination_state,
                destination_zip=load_data.destination_zip,
                destination_latitude=load_data.destination_latitude,
                destination_longitude=load_data.destination_longitude,
                weight=load_data.weight,
                commodity_type=load_data.commodity_type,
                hazardous_material=load_data.hazardous_material,
                temperature_controlled=load_data.temperature_controlled,
                required_equipment=load_data.required_equipment,
                priority=load_data.priority,
                revenue=load_data.revenue,
                estimated_miles=load_data.estimated_miles,
                status="created",
                assigned=False,
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(load)
            await self.db.flush()
            
            self.logger.info("Load created", load_id=load.id, load_number=load_data.load_number)
            
            return load
            
        except Exception as e:
            self.logger.error("Failed to create load", error=str(e))
            raise
    
    async def get_load(self, load_id: str) -> Optional[Load]:
        """Get load by ID."""
        try:
            stmt = select(Load).where(
                and_(
                    Load.id == load_id,
                    Load.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            load = result.scalar_one_or_none()
            
            return load
            
        except Exception as e:
            self.logger.error("Failed to get load", load_id=load_id, error=str(e))
            raise
    
    async def list_loads(
        self,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        customer_name: Optional[str] = None,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        assigned: Optional[bool] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Load], int]:
        """List loads with filtering."""
        try:
            conditions = [Load.tenant_id == self.tenant_id]
            
            if status:
                conditions.append(Load.status == status)
            
            if priority:
                conditions.append(Load.priority == priority)
            
            if customer_name:
                conditions.append(Load.customer_name.ilike(f"%{customer_name}%"))
            
            if origin_city:
                conditions.append(Load.origin_city.ilike(f"%{origin_city}%"))
            
            if destination_city:
                conditions.append(Load.destination_city.ilike(f"%{destination_city}%"))
            
            if assigned is not None:
                conditions.append(Load.assigned == assigned)
            
            if from_date:
                conditions.append(Load.created_at >= from_date)
            
            if to_date:
                conditions.append(Load.created_at <= to_date)
            
            # Get total count
            count_stmt = select(func.count(Load.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get loads
            stmt = (
                select(Load)
                .where(and_(*conditions))
                .order_by(desc(Load.created_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            loads = result.scalars().all()
            
            return list(loads), total_count
            
        except Exception as e:
            self.logger.error("Failed to list loads", error=str(e))
            raise
    
    async def get_unassigned_loads(self, limit: int = 50, offset: int = 0) -> Tuple[List[Load], int]:
        """Get unassigned loads."""
        return await self.list_loads(assigned=False, limit=limit, offset=offset)
    
    async def update_load(self, load_id: str, load_update: LoadUpdate) -> Optional[Load]:
        """Update load."""
        try:
            stmt = select(Load).where(
                and_(
                    Load.id == load_id,
                    Load.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            load = result.scalar_one_or_none()
            
            if load:
                # Update fields
                if load_update.customer_name is not None:
                    load.customer_name = load_update.customer_name
                if load_update.weight is not None:
                    load.weight = load_update.weight
                if load_update.commodity_type is not None:
                    load.commodity_type = load_update.commodity_type
                if load_update.priority is not None:
                    load.priority = load_update.priority
                if load_update.revenue is not None:
                    load.revenue = load_update.revenue
                if load_update.status is not None:
                    load.status = load_update.status
                
                load.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Load updated", load_id=load_id)
            
            return load
            
        except Exception as e:
            self.logger.error("Failed to update load", load_id=load_id, error=str(e))
            raise
    
    async def delete_load(self, load_id: str) -> bool:
        """Delete load."""
        try:
            stmt = select(Load).where(
                and_(
                    Load.id == load_id,
                    Load.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            load = result.scalar_one_or_none()
            
            if load:
                await self.db.delete(load)
                await self.db.flush()
                
                self.logger.info("Load deleted", load_id=load_id)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to delete load", load_id=load_id, error=str(e))
            raise
    
    # Assignment operations
    async def create_assignment(self, load_id: str, assignment_data: AssignmentCreate) -> Assignment:
        """Create a new assignment."""
        try:
            # Check if load exists
            load = await self.get_load(load_id)
            if not load:
                raise ValueError("Load not found")
            
            assignment = Assignment(
                load_id=load_id,
                assignment_number=assignment_data.assignment_number,
                driver_id=assignment_data.driver_id,
                truck_id=assignment_data.truck_id,
                estimated_pickup_time=assignment_data.estimated_pickup_time,
                estimated_delivery_time=assignment_data.estimated_delivery_time,
                driver_pay=assignment_data.driver_pay,
                route_miles=assignment_data.route_miles,
                status="created",
                approved=False,
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(assignment)
            await self.db.flush()
            
            # Update load status
            load.assigned = True
            load.current_assignment_id = assignment.id
            load.status = "assigned"
            load.updated_at = datetime.utcnow()
            
            self.logger.info(
                "Assignment created",
                assignment_id=assignment.id,
                load_id=load_id,
                assignment_number=assignment_data.assignment_number
            )
            
            return assignment
            
        except Exception as e:
            self.logger.error("Failed to create assignment", load_id=load_id, error=str(e))
            raise
    
    async def get_assignment(self, load_id: str, assignment_id: str) -> Optional[Assignment]:
        """Get assignment by ID."""
        try:
            stmt = select(Assignment).where(
                and_(
                    Assignment.id == assignment_id,
                    Assignment.load_id == load_id,
                    Assignment.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            assignment = result.scalar_one_or_none()
            
            return assignment
            
        except Exception as e:
            self.logger.error("Failed to get assignment", assignment_id=assignment_id, error=str(e))
            raise
    
    async def list_assignments(
        self,
        load_id: str,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Assignment], int]:
        """List assignments for a load."""
        try:
            conditions = [
                Assignment.load_id == load_id,
                Assignment.tenant_id == self.tenant_id
            ]
            
            if status:
                conditions.append(Assignment.status == status)
            
            # Get total count
            count_stmt = select(func.count(Assignment.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get assignments
            stmt = (
                select(Assignment)
                .where(and_(*conditions))
                .order_by(desc(Assignment.created_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            assignments = result.scalars().all()
            
            return list(assignments), total_count
            
        except Exception as e:
            self.logger.error("Failed to list assignments", load_id=load_id, error=str(e))
            raise
    
    async def update_assignment(self, load_id: str, assignment_id: str, assignment_update: AssignmentUpdate) -> Optional[Assignment]:
        """Update assignment."""
        try:
            stmt = select(Assignment).where(
                and_(
                    Assignment.id == assignment_id,
                    Assignment.load_id == load_id,
                    Assignment.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            assignment = result.scalar_one_or_none()
            
            if assignment:
                # Update fields
                if assignment_update.estimated_pickup_time is not None:
                    assignment.estimated_pickup_time = assignment_update.estimated_pickup_time
                if assignment_update.estimated_delivery_time is not None:
                    assignment.estimated_delivery_time = assignment_update.estimated_delivery_time
                if assignment_update.driver_pay is not None:
                    assignment.driver_pay = assignment_update.driver_pay
                if assignment_update.route_miles is not None:
                    assignment.route_miles = assignment_update.route_miles
                if assignment_update.status is not None:
                    assignment.status = assignment_update.status
                
                assignment.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Assignment updated", assignment_id=assignment_id)
            
            return assignment
            
        except Exception as e:
            self.logger.error("Failed to update assignment", assignment_id=assignment_id, error=str(e))
            raise
    
    async def approve_assignment(self, load_id: str, assignment_id: str) -> Optional[Assignment]:
        """Approve assignment."""
        try:
            stmt = select(Assignment).where(
                and_(
                    Assignment.id == assignment_id,
                    Assignment.load_id == load_id,
                    Assignment.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            assignment = result.scalar_one_or_none()
            
            if assignment:
                assignment.approved = True
                assignment.approved_at = datetime.utcnow()
                assignment.status = "approved"
                assignment.updated_at = datetime.utcnow()
                
                await self.db.flush()
                
                # Update load status
                load = await self.get_load(load_id)
                if load:
                    load.status = "in_progress"
                    load.updated_at = datetime.utcnow()
                
                self.logger.info("Assignment approved", assignment_id=assignment_id)
            
            return assignment
            
        except Exception as e:
            self.logger.error("Failed to approve assignment", assignment_id=assignment_id, error=str(e))
            raise
    
    async def delete_assignment(self, load_id: str, assignment_id: str) -> bool:
        """Delete assignment."""
        try:
            stmt = select(Assignment).where(
                and_(
                    Assignment.id == assignment_id,
                    Assignment.load_id == load_id,
                    Assignment.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            assignment = result.scalar_one_or_none()
            
            if assignment:
                await self.db.delete(assignment)
                await self.db.flush()
                
                # Update load status
                load = await self.get_load(load_id)
                if load:
                    load.assigned = False
                    load.current_assignment_id = None
                    load.status = "created"
                    load.updated_at = datetime.utcnow()
                
                self.logger.info("Assignment deleted", assignment_id=assignment_id)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to delete assignment", assignment_id=assignment_id, error=str(e))
            raise
    
    # Load statistics
    async def get_load_stats(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get load statistics."""
        try:
            conditions = [Load.tenant_id == self.tenant_id]
            
            if from_date:
                conditions.append(Load.created_at >= from_date)
            
            if to_date:
                conditions.append(Load.created_at <= to_date)
            
            # Total loads
            total_stmt = select(func.count(Load.id)).where(and_(*conditions))
            total_result = await self.db.execute(total_stmt)
            total_loads = total_result.scalar()
            
            # Assigned loads
            assigned_conditions = conditions + [Load.assigned == True]
            assigned_stmt = select(func.count(Load.id)).where(and_(*assigned_conditions))
            assigned_result = await self.db.execute(assigned_stmt)
            assigned_loads = assigned_result.scalar()
            
            # Completed loads
            completed_conditions = conditions + [Load.status == "completed"]
            completed_stmt = select(func.count(Load.id)).where(and_(*completed_conditions))
            completed_result = await self.db.execute(completed_stmt)
            completed_loads = completed_result.scalar()
            
            # Cancelled loads
            cancelled_conditions = conditions + [Load.status == "cancelled"]
            cancelled_stmt = select(func.count(Load.id)).where(and_(*cancelled_conditions))
            cancelled_result = await self.db.execute(cancelled_stmt)
            cancelled_loads = cancelled_result.scalar()
            
            # Total revenue
            revenue_stmt = select(func.sum(Load.revenue)).where(and_(*conditions))
            revenue_result = await self.db.execute(revenue_stmt)
            total_revenue = revenue_result.scalar() or 0.0
            
            # Average revenue per load
            avg_revenue = total_revenue / total_loads if total_loads > 0 else 0.0
            
            # Mock on-time delivery rate (would be calculated from actual delivery times)
            on_time_delivery_rate = 92.5
            
            return {
                "total_loads": total_loads,
                "assigned_loads": assigned_loads,
                "unassigned_loads": total_loads - assigned_loads,
                "completed_loads": completed_loads,
                "cancelled_loads": cancelled_loads,
                "total_revenue": float(total_revenue),
                "average_revenue_per_load": float(avg_revenue),
                "on_time_delivery_rate": on_time_delivery_rate
            }
            
        except Exception as e:
            self.logger.error("Failed to get load stats", error=str(e))
            raise
