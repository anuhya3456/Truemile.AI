"""
Optimization service for handling optimization operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.workflows import OptimizationRun
from app.schemas.optimization import OptimizationRequest
from app.infrastructure.logging import get_logger

logger = get_logger()


class OptimizationService:
    """Service for optimization operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def create_optimization_run(self, request: OptimizationRequest) -> str:
        """Create an optimization run record."""
        try:
            run = OptimizationRun(
                optimization_type=request.optimization_type,
                parameters=request.parameters,
                constraints=request.constraints,
                priority=request.priority,
                status="running",
                started_at=datetime.utcnow(),
                tenant_id=self.tenant_id
            )
            
            self.db.add(run)
            await self.db.flush()
            
            self.logger.info(
                "Optimization run created",
                run_id=run.id,
                optimization_type=request.optimization_type,
                priority=request.priority
            )
            
            return str(run.id)
            
        except Exception as e:
            self.logger.error("Failed to create optimization run", error=str(e))
            raise
    
    async def get_optimization_run(self, run_id: str) -> Optional[OptimizationRun]:
        """Get optimization run by ID."""
        try:
            stmt = select(OptimizationRun).where(
                and_(
                    OptimizationRun.id == run_id,
                    OptimizationRun.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            run = result.scalar_one_or_none()
            
            return run
            
        except Exception as e:
            self.logger.error("Failed to get optimization run", run_id=run_id, error=str(e))
            raise
    
    async def list_optimization_runs(
        self,
        optimization_type: Optional[str] = None,
        status: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[OptimizationRun], int]:
        """List optimization runs with filtering."""
        try:
            # Build query conditions
            conditions = [OptimizationRun.tenant_id == self.tenant_id]
            
            if optimization_type:
                conditions.append(OptimizationRun.optimization_type == optimization_type)
            
            if status:
                conditions.append(OptimizationRun.status == status)
            
            if from_date:
                conditions.append(OptimizationRun.started_at >= from_date)
            
            if to_date:
                conditions.append(OptimizationRun.started_at <= to_date)
            
            # Get total count
            count_stmt = select(func.count(OptimizationRun.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get runs
            stmt = (
                select(OptimizationRun)
                .where(and_(*conditions))
                .order_by(desc(OptimizationRun.started_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            runs = result.scalars().all()
            
            return list(runs), total_count
            
        except Exception as e:
            self.logger.error("Failed to list optimization runs", error=str(e))
            raise
    
    async def update_optimization_run(
        self,
        run_id: str,
        status: str,
        result: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        execution_time: Optional[float] = None
    ) -> None:
        """Update optimization run status and results."""
        try:
            if self.db:
                # Database update
                stmt = select(OptimizationRun).where(
                    and_(
                        OptimizationRun.id == run_id,
                        OptimizationRun.tenant_id == self.tenant_id
                    )
                )
                
                result_obj = await self.db.execute(stmt)
                run = result_obj.scalar_one_or_none()
                
                if run:
                    run.status = status
                    run.result = result
                    run.error = error
                    run.execution_time = execution_time
                    
                    if status == "completed":
                        run.completed_at = datetime.utcnow()
                    elif status == "failed":
                        run.completed_at = datetime.utcnow()
                    
                    run.updated_at = datetime.utcnow()
                    await self.db.flush()
                    
                    self.logger.info(
                        "Optimization run updated",
                        run_id=run_id,
                        status=status
                    )
            else:
                # In-memory update for background tasks
                self.logger.info(
                    "Optimization run status updated (in-memory)",
                    run_id=run_id,
                    status=status
                )
                
        except Exception as e:
            self.logger.error("Failed to update optimization run", run_id=run_id, error=str(e))
            raise
    
    async def get_optimization_stats(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get optimization statistics."""
        try:
            conditions = [OptimizationRun.tenant_id == self.tenant_id]
            
            if from_date:
                conditions.append(OptimizationRun.started_at >= from_date)
            
            if to_date:
                conditions.append(OptimizationRun.started_at <= to_date)
            
            # Total runs
            total_stmt = select(func.count(OptimizationRun.id)).where(and_(*conditions))
            total_result = await self.db.execute(total_stmt)
            total_runs = total_result.scalar()
            
            # Successful runs
            success_conditions = conditions + [OptimizationRun.status == "completed"]
            success_stmt = select(func.count(OptimizationRun.id)).where(and_(*success_conditions))
            success_result = await self.db.execute(success_stmt)
            successful_runs = success_result.scalar()
            
            # Failed runs
            failed_conditions = conditions + [OptimizationRun.status == "failed"]
            failed_stmt = select(func.count(OptimizationRun.id)).where(and_(*failed_conditions))
            failed_result = await self.db.execute(failed_stmt)
            failed_runs = failed_result.scalar()
            
            # Average execution time
            avg_time_stmt = select(func.avg(OptimizationRun.execution_time)).where(
                and_(*conditions, OptimizationRun.execution_time.is_not(None))
            )
            avg_time_result = await self.db.execute(avg_time_stmt)
            average_execution_time = avg_time_result.scalar() or 0.0
            
            # Optimization types
            types_stmt = (
                select(OptimizationRun.optimization_type, func.count(OptimizationRun.id))
                .where(and_(*conditions))
                .group_by(OptimizationRun.optimization_type)
            )
            types_result = await self.db.execute(types_stmt)
            optimization_types = dict(types_result.all())
            
            return {
                "total_runs": total_runs,
                "successful_runs": successful_runs,
                "failed_runs": failed_runs,
                "average_execution_time": float(average_execution_time),
                "optimization_types": optimization_types
            }
            
        except Exception as e:
            self.logger.error("Failed to get optimization stats", error=str(e))
            raise
    
    async def apply_recommendation(self, recommendation_id: str) -> bool:
        """Apply an optimization recommendation."""
        try:
            # This would implement the logic to apply a recommendation
            # For now, we'll just log it
            self.logger.info(
                "Applying recommendation",
                recommendation_id=recommendation_id
            )
            
            # In a real implementation, this would:
            # 1. Get the recommendation details
            # 2. Apply the changes to assignments, schedules, etc.
            # 3. Update the database
            # 4. Trigger appropriate events
            
            return True
            
        except Exception as e:
            self.logger.error(
                "Failed to apply recommendation",
                recommendation_id=recommendation_id,
                error=str(e)
            )
            return False
