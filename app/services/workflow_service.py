"""
Workflow service for handling workflow operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.workflows import Workflow, WorkflowStep
from app.schemas.workflows import WorkflowExecuteRequest
from app.infrastructure.logging import get_logger

logger = get_logger()


class WorkflowService:
    """Service for workflow operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def create_workflow_execution(
        self,
        workflow_type: str,
        trigger_event: Dict[str, Any],
        initial_data: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create a workflow execution record."""
        try:
            workflow = Workflow(
                workflow_type=workflow_type,
                trigger_event=trigger_event,
                initial_data=initial_data or {},
                status="running",
                started_at=datetime.utcnow(),
                current_step=0,
                total_steps=1,  # Would be calculated from workflow definition
                tenant_id=self.tenant_id
            )
            
            self.db.add(workflow)
            await self.db.flush()
            
            self.logger.info(
                "Workflow execution created",
                workflow_id=workflow.id,
                workflow_type=workflow_type
            )
            
            return str(workflow.id)
            
        except Exception as e:
            self.logger.error("Failed to create workflow execution", error=str(e))
            raise
    
    async def get_workflow_execution(self, workflow_id: str) -> Optional[Workflow]:
        """Get workflow execution by ID."""
        try:
            stmt = select(Workflow).where(
                and_(
                    Workflow.id == workflow_id,
                    Workflow.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            workflow = result.scalar_one_or_none()
            
            return workflow
            
        except Exception as e:
            self.logger.error("Failed to get workflow execution", workflow_id=workflow_id, error=str(e))
            raise
    
    async def list_workflow_executions(
        self,
        workflow_type: Optional[str] = None,
        status: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Workflow], int]:
        """List workflow executions with filtering."""
        try:
            conditions = [Workflow.tenant_id == self.tenant_id]
            
            if workflow_type:
                conditions.append(Workflow.workflow_type == workflow_type)
            
            if status:
                conditions.append(Workflow.status == status)
            
            if from_date:
                conditions.append(Workflow.started_at >= from_date)
            
            if to_date:
                conditions.append(Workflow.started_at <= to_date)
            
            # Get total count
            count_stmt = select(func.count(Workflow.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get workflows
            stmt = (
                select(Workflow)
                .where(and_(*conditions))
                .order_by(desc(Workflow.started_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            workflows = result.scalars().all()
            
            return list(workflows), total_count
            
        except Exception as e:
            self.logger.error("Failed to list workflow executions", error=str(e))
            raise
    
    async def get_active_workflows(self, limit: int = 50, offset: int = 0) -> Tuple[List[Workflow], int]:
        """Get active workflow executions."""
        return await self.list_workflow_executions(
            status="running",
            limit=limit,
            offset=offset
        )
    
    async def update_workflow_execution(
        self,
        workflow_id: str,
        status: str,
        result: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        execution_time: Optional[float] = None
    ) -> None:
        """Update workflow execution status and results."""
        try:
            if self.db:
                # Database update
                stmt = select(Workflow).where(
                    and_(
                        Workflow.id == workflow_id,
                        Workflow.tenant_id == self.tenant_id
                    )
                )
                
                result_obj = await self.db.execute(stmt)
                workflow = result_obj.scalar_one_or_none()
                
                if workflow:
                    workflow.status = status
                    workflow.result = result
                    workflow.error = error
                    workflow.execution_time = execution_time
                    
                    if status in ["completed", "failed", "cancelled"]:
                        workflow.completed_at = datetime.utcnow()
                    
                    workflow.updated_at = datetime.utcnow()
                    await self.db.flush()
                    
                    self.logger.info(
                        "Workflow execution updated",
                        workflow_id=workflow_id,
                        status=status
                    )
            else:
                # In-memory update for background tasks
                self.logger.info(
                    "Workflow execution status updated (in-memory)",
                    workflow_id=workflow_id,
                    status=status
                )
                
        except Exception as e:
            self.logger.error("Failed to update workflow execution", workflow_id=workflow_id, error=str(e))
            raise
    
    async def get_workflow_steps(self, workflow_id: str) -> List[WorkflowStep]:
        """Get workflow execution steps."""
        try:
            stmt = select(WorkflowStep).where(
                and_(
                    WorkflowStep.workflow_id == workflow_id,
                    WorkflowStep.tenant_id == self.tenant_id
                )
            ).order_by(WorkflowStep.started_at)
            
            result = await self.db.execute(stmt)
            steps = result.scalars().all()
            
            return list(steps)
            
        except Exception as e:
            self.logger.error("Failed to get workflow steps", workflow_id=workflow_id, error=str(e))
            raise
    
    async def get_workflow_stats(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get workflow statistics."""
        try:
            conditions = [Workflow.tenant_id == self.tenant_id]
            
            if from_date:
                conditions.append(Workflow.started_at >= from_date)
            
            if to_date:
                conditions.append(Workflow.started_at <= to_date)
            
            # Total executions
            total_stmt = select(func.count(Workflow.id)).where(and_(*conditions))
            total_result = await self.db.execute(total_stmt)
            total_executions = total_result.scalar()
            
            # Completed executions
            completed_conditions = conditions + [Workflow.status == "completed"]
            completed_stmt = select(func.count(Workflow.id)).where(and_(*completed_conditions))
            completed_result = await self.db.execute(completed_stmt)
            completed_executions = completed_result.scalar()
            
            # Failed executions
            failed_conditions = conditions + [Workflow.status == "failed"]
            failed_stmt = select(func.count(Workflow.id)).where(and_(*failed_conditions))
            failed_result = await self.db.execute(failed_stmt)
            failed_executions = failed_result.scalar()
            
            # Cancelled executions
            cancelled_conditions = conditions + [Workflow.status == "cancelled"]
            cancelled_stmt = select(func.count(Workflow.id)).where(and_(*cancelled_conditions))
            cancelled_result = await self.db.execute(cancelled_stmt)
            cancelled_executions = cancelled_result.scalar()
            
            # Active executions
            active_conditions = conditions + [Workflow.status == "running"]
            active_stmt = select(func.count(Workflow.id)).where(and_(*active_conditions))
            active_result = await self.db.execute(active_stmt)
            active_executions = active_result.scalar()
            
            # Average execution time (mock calculation)
            avg_time_stmt = select(func.avg(Workflow.execution_time)).where(
                and_(*conditions, Workflow.execution_time.is_not(None))
            )
            avg_time_result = await self.db.execute(avg_time_stmt)
            avg_time = avg_time_result.scalar() or 0.0
            average_execution_time_minutes = float(avg_time) / 60.0
            
            # Workflow types
            types_stmt = (
                select(Workflow.workflow_type, func.count(Workflow.id))
                .where(and_(*conditions))
                .group_by(Workflow.workflow_type)
            )
            types_result = await self.db.execute(types_stmt)
            workflow_types = dict(types_result.all())
            
            return {
                "total_executions": total_executions,
                "completed_executions": completed_executions,
                "failed_executions": failed_executions,
                "cancelled_executions": cancelled_executions,
                "active_executions": active_executions,
                "average_execution_time_minutes": average_execution_time_minutes,
                "workflow_types": workflow_types
            }
            
        except Exception as e:
            self.logger.error("Failed to get workflow stats", error=str(e))
            raise
