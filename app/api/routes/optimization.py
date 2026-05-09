"""
Optimization API routes.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.optimization import (
    OptimizationRequest, OptimizationResponse, OptimizationHistoryResponse,
    OptimizationStatsResponse, OptimizationRecommendation
)
from app.services.optimization_service import OptimizationService
from app.optimization.engine import OptimizationEngine
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


@router.post("/run", response_model=OptimizationResponse)
async def run_optimization(
    request: OptimizationRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Run optimization for loads, fleet, or routes."""
    try:
        optimization_service = OptimizationService(db, tenant_id)
        
        # Create optimization run record
        run_id = await optimization_service.create_optimization_run(request)
        
        # Run optimization in background
        background_tasks.add_task(
            run_optimization_task,
            run_id=run_id,
            request=request,
            tenant_id=tenant_id
        )
        
        logger.info(
            "Optimization started",
            run_id=run_id,
            optimization_type=request.optimization_type,
            priority=request.priority
        )
        
        return OptimizationResponse(
            run_id=run_id,
            status="running",
            optimization_type=request.optimization_type,
            started_at=datetime.utcnow(),
            message="Optimization started successfully"
        )
        
    except Exception as e:
        logger.error("Failed to start optimization", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to start optimization")


async def run_optimization_task(
    run_id: str,
    request: OptimizationRequest,
    tenant_id: str
):
    """Background task to run optimization."""
    try:
        optimization_engine = OptimizationEngine(tenant_id)
        optimization_service = OptimizationService(None, tenant_id)  # No DB needed for updates
        
        # Run the optimization
        result = await optimization_engine.optimize(
            optimization_type=request.optimization_type,
            parameters=request.parameters,
            constraints=request.constraints or {}
        )
        
        # Update the run with results
        await optimization_service.update_optimization_run(
            run_id=run_id,
            status="completed",
            result=result,
            execution_time=result.get("execution_time", 0)
        )
        
        logger.info(
            "Optimization completed",
            run_id=run_id,
            recommendations_count=len(result.get("recommendations", [])),
            execution_time=result.get("execution_time", 0)
        )
        
    except Exception as e:
        logger.error("Optimization task failed", run_id=run_id, error=str(e))
        
        # Update run with error
        optimization_service = OptimizationService(None, tenant_id)
        await optimization_service.update_optimization_run(
            run_id=run_id,
            status="failed",
            error=str(e)
        )


@router.get("/run/{run_id}", response_model=OptimizationResponse)
async def get_optimization_run(
    run_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get optimization run status and results."""
    try:
        optimization_service = OptimizationService(db, tenant_id)
        run = await optimization_service.get_optimization_run(run_id)
        
        if not run:
            raise HTTPException(status_code=404, detail="Optimization run not found")
        
        return OptimizationResponse.from_orm(run)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get optimization run", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get optimization run")


@router.get("/history", response_model=OptimizationHistoryResponse)
async def get_optimization_history(
    optimization_type: Optional[str] = Query(None, description="Filter by optimization type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    from_date: Optional[datetime] = Query(None, description="Filter from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter to this date"),
    limit: int = Query(50, ge=1, le=500, description="Number of runs to return"),
    offset: int = Query(0, ge=0, description="Number of runs to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get optimization run history."""
    try:
        optimization_service = OptimizationService(db, tenant_id)
        
        runs, total_count = await optimization_service.list_optimization_runs(
            optimization_type=optimization_type,
            status=status,
            from_date=from_date,
            to_date=to_date,
            limit=limit,
            offset=offset
        )
        
        return OptimizationHistoryResponse(
            runs=[OptimizationResponse.from_orm(run) for run in runs],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to get optimization history", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get optimization history")


@router.get("/stats", response_model=OptimizationStatsResponse)
async def get_optimization_stats(
    from_date: Optional[datetime] = Query(None, description="Stats from this date"),
    to_date: Optional[datetime] = Query(None, description="Stats to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get optimization statistics."""
    try:
        optimization_service = OptimizationService(db, tenant_id)
        stats = await optimization_service.get_optimization_stats(from_date, to_date)
        
        return OptimizationStatsResponse(
            total_runs=stats["total_runs"],
            successful_runs=stats["successful_runs"],
            failed_runs=stats["failed_runs"],
            average_execution_time=stats["average_execution_time"],
            optimization_types=stats["optimization_types"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get optimization stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get optimization statistics")


@router.post("/recommendations/apply")
async def apply_optimization_recommendations(
    run_id: str,
    recommendation_ids: List[str],
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Apply optimization recommendations."""
    try:
        optimization_service = OptimizationService(db, tenant_id)
        
        # Get the optimization run
        run = await optimization_service.get_optimization_run(run_id)
        if not run:
            raise HTTPException(status_code=404, detail="Optimization run not found")
        
        if run.status != "completed":
            raise HTTPException(status_code=400, detail="Optimization run must be completed before applying recommendations")
        
        # Apply recommendations in background
        background_tasks.add_task(
            apply_recommendations_task,
            run_id=run_id,
            recommendation_ids=recommendation_ids,
            tenant_id=tenant_id
        )
        
        logger.info(
            "Started applying optimization recommendations",
            run_id=run_id,
            recommendation_count=len(recommendation_ids)
        )
        
        return {"message": "Started applying recommendations", "recommendation_count": len(recommendation_ids)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to apply recommendations", run_id=run_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to apply recommendations")


async def apply_recommendations_task(
    run_id: str,
    recommendation_ids: List[str],
    tenant_id: str
):
    """Background task to apply optimization recommendations."""
    try:
        optimization_service = OptimizationService(None, tenant_id)
        
        # Apply each recommendation
        applied_count = 0
        failed_count = 0
        
        for rec_id in recommendation_ids:
            try:
                success = await optimization_service.apply_recommendation(rec_id)
                if success:
                    applied_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                logger.error("Failed to apply recommendation", recommendation_id=rec_id, error=str(e))
                failed_count += 1
        
        logger.info(
            "Completed applying recommendations",
            run_id=run_id,
            applied_count=applied_count,
            failed_count=failed_count
        )
        
    except Exception as e:
        logger.error("Apply recommendations task failed", run_id=run_id, error=str(e))


@router.get("/types")
async def get_optimization_types(
    tenant_id: str = Depends(get_current_tenant)
):
    """Get available optimization types."""
    try:
        optimization_engine = OptimizationEngine(tenant_id)
        types = await optimization_engine.get_available_types()
        
        return {"optimization_types": types}
        
    except Exception as e:
        logger.error("Failed to get optimization types", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get optimization types")
