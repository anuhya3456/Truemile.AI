"""
Loads API routes.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.loads import (
    LoadCreate, LoadResponse, LoadUpdate, LoadListResponse,
    AssignmentCreate, AssignmentResponse, AssignmentUpdate, AssignmentListResponse,
    LoadStatsResponse
)
from app.services.load_service import LoadService
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


# Load endpoints
@router.post("/", response_model=LoadResponse)
async def create_load(
    load: LoadCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new load."""
    try:
        load_service = LoadService(db, tenant_id)
        created_load = await load_service.create_load(load)
        
        # Trigger load created event in background
        background_tasks.add_task(
            trigger_load_created_event,
            load_id=created_load.id,
            tenant_id=tenant_id
        )
        
        logger.info("Load created", load_id=created_load.id, load_number=load.load_number)
        
        return LoadResponse.from_orm(created_load)
        
    except Exception as e:
        logger.error("Failed to create load", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create load")


async def trigger_load_created_event(load_id: str, tenant_id: str):
    """Trigger load created event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="load_created",
            data={"load_id": load_id},
            entity_type="load",
            entity_id=load_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger load created event", load_id=load_id, error=str(e))


@router.get("/", response_model=LoadListResponse)
async def list_loads(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    customer_name: Optional[str] = Query(None, description="Filter by customer name"),
    origin_city: Optional[str] = Query(None, description="Filter by origin city"),
    destination_city: Optional[str] = Query(None, description="Filter by destination city"),
    assigned: Optional[bool] = Query(None, description="Filter by assignment status"),
    from_date: Optional[datetime] = Query(None, description="Filter from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter to this date"),
    limit: int = Query(50, ge=1, le=500, description="Number of loads to return"),
    offset: int = Query(0, ge=0, description="Number of loads to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List loads with filtering."""
    try:
        load_service = LoadService(db, tenant_id)
        
        loads, total_count = await load_service.list_loads(
            status=status,
            priority=priority,
            customer_name=customer_name,
            origin_city=origin_city,
            destination_city=destination_city,
            assigned=assigned,
            from_date=from_date,
            to_date=to_date,
            limit=limit,
            offset=offset
        )
        
        return LoadListResponse(
            loads=[LoadResponse.from_orm(load) for load in loads],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list loads", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list loads")


@router.get("/unassigned", response_model=LoadListResponse)
async def get_unassigned_loads(
    limit: int = Query(50, ge=1, le=500, description="Number of loads to return"),
    offset: int = Query(0, ge=0, description="Number of loads to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get unassigned loads."""
    try:
        load_service = LoadService(db, tenant_id)
        
        loads, total_count = await load_service.get_unassigned_loads(limit, offset)
        
        return LoadListResponse(
            loads=[LoadResponse.from_orm(load) for load in loads],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to get unassigned loads", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get unassigned loads")


@router.get("/{load_id}", response_model=LoadResponse)
async def get_load(
    load_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get load by ID."""
    try:
        load_service = LoadService(db, tenant_id)
        load = await load_service.get_load(load_id)
        
        if not load:
            raise HTTPException(status_code=404, detail="Load not found")
        
        return LoadResponse.from_orm(load)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get load", load_id=load_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get load")


@router.put("/{load_id}", response_model=LoadResponse)
async def update_load(
    load_id: str,
    load_update: LoadUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update load."""
    try:
        load_service = LoadService(db, tenant_id)
        updated_load = await load_service.update_load(load_id, load_update)
        
        if not updated_load:
            raise HTTPException(status_code=404, detail="Load not found")
        
        logger.info("Load updated", load_id=load_id)
        
        return LoadResponse.from_orm(updated_load)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update load", load_id=load_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update load")


@router.delete("/{load_id}")
async def delete_load(
    load_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Delete load."""
    try:
        load_service = LoadService(db, tenant_id)
        success = await load_service.delete_load(load_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Load not found")
        
        logger.info("Load deleted", load_id=load_id)
        
        return {"message": "Load deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete load", load_id=load_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete load")


# Assignment endpoints
@router.post("/{load_id}/assignments", response_model=AssignmentResponse)
async def create_assignment(
    load_id: str,
    assignment: AssignmentCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create assignment for load."""
    try:
        load_service = LoadService(db, tenant_id)
        created_assignment = await load_service.create_assignment(load_id, assignment)
        
        # Trigger assignment created event in background
        background_tasks.add_task(
            trigger_assignment_created_event,
            assignment_id=created_assignment.id,
            load_id=load_id,
            tenant_id=tenant_id
        )
        
        logger.info("Assignment created", assignment_id=created_assignment.id, load_id=load_id)
        
        return AssignmentResponse.from_orm(created_assignment)
        
    except Exception as e:
        logger.error("Failed to create assignment", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create assignment")


async def trigger_assignment_created_event(assignment_id: str, load_id: str, tenant_id: str):
    """Trigger assignment created event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="assignment_created",
            data={"assignment_id": assignment_id, "load_id": load_id},
            entity_type="assignment",
            entity_id=assignment_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger assignment created event", assignment_id=assignment_id, error=str(e))


@router.get("/{load_id}/assignments", response_model=AssignmentListResponse)
async def list_assignments(
    load_id: str,
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=500, description="Number of assignments to return"),
    offset: int = Query(0, ge=0, description="Number of assignments to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List assignments for load."""
    try:
        load_service = LoadService(db, tenant_id)
        
        assignments, total_count = await load_service.list_assignments(
            load_id=load_id,
            status=status,
            limit=limit,
            offset=offset
        )
        
        return AssignmentListResponse(
            assignments=[AssignmentResponse.from_orm(assignment) for assignment in assignments],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list assignments", load_id=load_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list assignments")


@router.get("/{load_id}/assignments/{assignment_id}", response_model=AssignmentResponse)
async def get_assignment(
    load_id: str,
    assignment_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get assignment by ID."""
    try:
        load_service = LoadService(db, tenant_id)
        assignment = await load_service.get_assignment(load_id, assignment_id)
        
        if not assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        return AssignmentResponse.from_orm(assignment)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get assignment", assignment_id=assignment_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get assignment")


@router.put("/{load_id}/assignments/{assignment_id}", response_model=AssignmentResponse)
async def update_assignment(
    load_id: str,
    assignment_id: str,
    assignment_update: AssignmentUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update assignment."""
    try:
        load_service = LoadService(db, tenant_id)
        updated_assignment = await load_service.update_assignment(load_id, assignment_id, assignment_update)
        
        if not updated_assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        logger.info("Assignment updated", assignment_id=assignment_id)
        
        return AssignmentResponse.from_orm(updated_assignment)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update assignment", assignment_id=assignment_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update assignment")


@router.post("/{load_id}/assignments/{assignment_id}/approve")
async def approve_assignment(
    load_id: str,
    assignment_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Approve assignment."""
    try:
        load_service = LoadService(db, tenant_id)
        approved_assignment = await load_service.approve_assignment(load_id, assignment_id)
        
        if not approved_assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        # Trigger assignment approved event in background
        background_tasks.add_task(
            trigger_assignment_approved_event,
            assignment_id=assignment_id,
            load_id=load_id,
            tenant_id=tenant_id
        )
        
        logger.info("Assignment approved", assignment_id=assignment_id)
        
        return {"message": "Assignment approved successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to approve assignment", assignment_id=assignment_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to approve assignment")


async def trigger_assignment_approved_event(assignment_id: str, load_id: str, tenant_id: str):
    """Trigger assignment approved event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="assignment_approved",
            data={"assignment_id": assignment_id, "load_id": load_id},
            entity_type="assignment",
            entity_id=assignment_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger assignment approved event", assignment_id=assignment_id, error=str(e))


@router.delete("/{load_id}/assignments/{assignment_id}")
async def delete_assignment(
    load_id: str,
    assignment_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Delete assignment."""
    try:
        load_service = LoadService(db, tenant_id)
        success = await load_service.delete_assignment(load_id, assignment_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        logger.info("Assignment deleted", assignment_id=assignment_id)
        
        return {"message": "Assignment deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete assignment", assignment_id=assignment_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete assignment")


# Load stats
@router.get("/stats/summary", response_model=LoadStatsResponse)
async def get_load_stats(
    from_date: Optional[datetime] = Query(None, description="Stats from this date"),
    to_date: Optional[datetime] = Query(None, description="Stats to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get load statistics."""
    try:
        load_service = LoadService(db, tenant_id)
        stats = await load_service.get_load_stats(from_date, to_date)
        
        return LoadStatsResponse(
            total_loads=stats["total_loads"],
            assigned_loads=stats["assigned_loads"],
            unassigned_loads=stats["unassigned_loads"],
            completed_loads=stats["completed_loads"],
            cancelled_loads=stats["cancelled_loads"],
            total_revenue=stats["total_revenue"],
            average_revenue_per_load=stats["average_revenue_per_load"],
            on_time_delivery_rate=stats["on_time_delivery_rate"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get load stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get load statistics")
