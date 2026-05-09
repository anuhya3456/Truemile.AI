"""
Workflows API routes.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.workflows import (
    WorkflowExecuteRequest, WorkflowResponse, WorkflowListResponse,
    WorkflowStepResponse, WorkflowStatsResponse
)
from app.services.workflow_service import WorkflowService
from app.orchestration.workflow_engine import WorkflowEngine
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


@router.post("/{workflow_type}/execute", response_model=WorkflowResponse)
async def execute_workflow(
    workflow_type: str,
    request: WorkflowExecuteRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Execute a workflow."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        
        # Create workflow execution record
        workflow_id = await workflow_service.create_workflow_execution(
            workflow_type=workflow_type,
            trigger_event=request.trigger_event,
            initial_data=request.initial_data
        )
        
        # Execute workflow in background
        background_tasks.add_task(
            execute_workflow_task,
            workflow_id=workflow_id,
            workflow_type=workflow_type,
            request=request,
            tenant_id=tenant_id
        )
        
        logger.info(
            "Workflow execution started",
            workflow_id=workflow_id,
            workflow_type=workflow_type
        )
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            workflow_type=workflow_type,
            status="running",
            started_at=datetime.utcnow(),
            message="Workflow execution started successfully"
        )
        
    except Exception as e:
        logger.error("Failed to start workflow execution", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to start workflow execution")


async def execute_workflow_task(
    workflow_id: str,
    workflow_type: str,
    request: WorkflowExecuteRequest,
    tenant_id: str
):
    """Background task to execute workflow."""
    try:
        workflow_engine = WorkflowEngine(tenant_id)
        workflow_service = WorkflowService(None, tenant_id)  # No DB needed for updates
        
        # Execute the workflow
        result = await workflow_engine.execute_workflow(
            workflow_type=workflow_type,
            trigger_event=request.trigger_event,
            initial_data=request.initial_data
        )
        
        # Update the workflow execution with results
        await workflow_service.update_workflow_execution(
            workflow_id=workflow_id,
            status=result["status"],
            result=result.get("result"),
            execution_time=result.get("execution_time", 0)
        )
        
        logger.info(
            "Workflow execution completed",
            workflow_id=workflow_id,
            status=result["status"],
            execution_time=result.get("execution_time", 0)
        )
        
    except Exception as e:
        logger.error("Workflow execution task failed", workflow_id=workflow_id, error=str(e))
        
        # Update workflow with error
        workflow_service = WorkflowService(None, tenant_id)
        await workflow_service.update_workflow_execution(
            workflow_id=workflow_id,
            status="failed",
            error=str(e)
        )


@router.get("/", response_model=WorkflowListResponse)
async def list_workflows(
    workflow_type: Optional[str] = Query(None, description="Filter by workflow type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    from_date: Optional[datetime] = Query(None, description="Filter from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter to this date"),
    limit: int = Query(50, ge=1, le=500, description="Number of workflows to return"),
    offset: int = Query(0, ge=0, description="Number of workflows to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List workflow executions."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        
        workflows, total_count = await workflow_service.list_workflow_executions(
            workflow_type=workflow_type,
            status=status,
            from_date=from_date,
            to_date=to_date,
            limit=limit,
            offset=offset
        )
        
        return WorkflowListResponse(
            workflows=[WorkflowResponse.from_orm(workflow) for workflow in workflows],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list workflows", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list workflows")


@router.get("/active", response_model=WorkflowListResponse)
async def get_active_workflows(
    limit: int = Query(50, ge=1, le=500, description="Number of workflows to return"),
    offset: int = Query(0, ge=0, description="Number of workflows to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get active workflow executions."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        
        workflows, total_count = await workflow_service.get_active_workflows(limit, offset)
        
        return WorkflowListResponse(
            workflows=[WorkflowResponse.from_orm(workflow) for workflow in workflows],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to get active workflows", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get active workflows")


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get workflow execution by ID."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        workflow = await workflow_service.get_workflow_execution(workflow_id)
        
        if not workflow:
            raise HTTPException(status_code=404, detail="Workflow execution not found")
        
        return WorkflowResponse.from_orm(workflow)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get workflow", workflow_id=workflow_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow execution")


@router.get("/{workflow_id}/status")
async def get_workflow_status(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get workflow execution status."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        workflow = await workflow_service.get_workflow_execution(workflow_id)
        
        if not workflow:
            raise HTTPException(status_code=404, detail="Workflow execution not found")
        
        return {
            "workflow_id": workflow_id,
            "status": workflow.status,
            "started_at": workflow.started_at,
            "completed_at": workflow.completed_at,
            "current_step": workflow.current_step,
            "total_steps": workflow.total_steps,
            "progress": f"{workflow.current_step}/{workflow.total_steps}" if workflow.total_steps > 0 else "0/0"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get workflow status", workflow_id=workflow_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow status")


@router.post("/{workflow_id}/cancel")
async def cancel_workflow(
    workflow_id: str,
    background_tasks: BackgroundTasks,
    reason: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Cancel workflow execution."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        
        # Cancel workflow in background
        background_tasks.add_task(
            cancel_workflow_task,
            workflow_id=workflow_id,
            reason=reason,
            tenant_id=tenant_id
        )
        
        logger.info("Workflow cancellation requested", workflow_id=workflow_id, reason=reason)
        
        return {"message": "Workflow cancellation requested"}
        
    except Exception as e:
        logger.error("Failed to cancel workflow", workflow_id=workflow_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to cancel workflow")


async def cancel_workflow_task(workflow_id: str, reason: str, tenant_id: str):
    """Background task to cancel workflow."""
    try:
        workflow_engine = WorkflowEngine(tenant_id)
        workflow_service = WorkflowService(None, tenant_id)
        
        # Cancel the workflow
        success = await workflow_engine.cancel_workflow(workflow_id)
        
        if success:
            # Update workflow status
            await workflow_service.update_workflow_execution(
                workflow_id=workflow_id,
                status="cancelled",
                result={"cancellation_reason": reason}
            )
            
            logger.info("Workflow cancelled successfully", workflow_id=workflow_id)
        else:
            logger.warning("Failed to cancel workflow", workflow_id=workflow_id)
        
    except Exception as e:
        logger.error("Cancel workflow task failed", workflow_id=workflow_id, error=str(e))


@router.get("/{workflow_id}/steps", response_model=List[WorkflowStepResponse])
async def get_workflow_steps(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get workflow execution steps."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        steps = await workflow_service.get_workflow_steps(workflow_id)
        
        return [WorkflowStepResponse.from_orm(step) for step in steps]
        
    except Exception as e:
        logger.error("Failed to get workflow steps", workflow_id=workflow_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow steps")


@router.get("/types/list")
async def get_workflow_types(
    tenant_id: str = Depends(get_current_tenant)
):
    """Get available workflow types."""
    try:
        workflow_engine = WorkflowEngine(tenant_id)
        types = await workflow_engine.get_available_workflow_types()
        
        return {"workflow_types": types}
        
    except Exception as e:
        logger.error("Failed to get workflow types", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow types")


@router.get("/stats/summary", response_model=WorkflowStatsResponse)
async def get_workflow_stats(
    from_date: Optional[datetime] = Query(None, description="Stats from this date"),
    to_date: Optional[datetime] = Query(None, description="Stats to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get workflow statistics."""
    try:
        workflow_service = WorkflowService(db, tenant_id)
        stats = await workflow_service.get_workflow_stats(from_date, to_date)
        
        return WorkflowStatsResponse(
            total_executions=stats["total_executions"],
            completed_executions=stats["completed_executions"],
            failed_executions=stats["failed_executions"],
            cancelled_executions=stats["cancelled_executions"],
            active_executions=stats["active_executions"],
            average_execution_time_minutes=stats["average_execution_time_minutes"],
            workflow_types=stats["workflow_types"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get workflow stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow statistics")
