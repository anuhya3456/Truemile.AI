"""
Approvals API routes.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.schemas.approvals import (
    ApprovalCreate, ApprovalResponse, ApprovalUpdate, ApprovalListResponse,
    ApprovalStatsResponse
)
from app.services.approval_service import ApprovalService
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


@router.post("/", response_model=ApprovalResponse)
async def create_approval_request(
    approval: ApprovalCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Create a new approval request."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        created_approval = await approval_service.create_approval_request(approval)
        
        # Trigger approval requested event in background
        background_tasks.add_task(
            trigger_approval_requested_event,
            approval_id=created_approval.id,
            tenant_id=tenant_id
        )
        
        logger.info("Approval request created", approval_id=created_approval.id, approval_type=approval.approval_type)
        
        return ApprovalResponse.from_orm(created_approval)
        
    except Exception as e:
        logger.error("Failed to create approval request", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create approval request")


async def trigger_approval_requested_event(approval_id: str, tenant_id: str):
    """Trigger approval requested event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="approval_requested",
            data={"approval_id": approval_id},
            entity_type="approval",
            entity_id=approval_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger approval requested event", approval_id=approval_id, error=str(e))


@router.get("/", response_model=ApprovalListResponse)
async def list_approvals(
    approval_type: Optional[str] = Query(None, description="Filter by approval type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    requester_id: Optional[str] = Query(None, description="Filter by requester ID"),
    approver_id: Optional[str] = Query(None, description="Filter by approver ID"),
    from_date: Optional[datetime] = Query(None, description="Filter from this date"),
    to_date: Optional[datetime] = Query(None, description="Filter to this date"),
    limit: int = Query(50, ge=1, le=500, description="Number of approvals to return"),
    offset: int = Query(0, ge=0, description="Number of approvals to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """List approval requests."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        
        approvals, total_count = await approval_service.list_approvals(
            approval_type=approval_type,
            status=status,
            requester_id=requester_id,
            approver_id=approver_id,
            from_date=from_date,
            to_date=to_date,
            limit=limit,
            offset=offset
        )
        
        return ApprovalListResponse(
            approvals=[ApprovalResponse.from_orm(approval) for approval in approvals],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to list approvals", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list approvals")


@router.get("/pending", response_model=ApprovalListResponse)
async def get_pending_approvals(
    approver_id: Optional[str] = Query(None, description="Filter by approver ID"),
    limit: int = Query(50, ge=1, le=500, description="Number of approvals to return"),
    offset: int = Query(0, ge=0, description="Number of approvals to skip"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get pending approval requests."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        
        approvals, total_count = await approval_service.get_pending_approvals(
            approver_id=approver_id,
            limit=limit,
            offset=offset
        )
        
        return ApprovalListResponse(
            approvals=[ApprovalResponse.from_orm(approval) for approval in approvals],
            total_count=total_count,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error("Failed to get pending approvals", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get pending approvals")


@router.get("/{approval_id}", response_model=ApprovalResponse)
async def get_approval(
    approval_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get approval request by ID."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        approval = await approval_service.get_approval(approval_id)
        
        if not approval:
            raise HTTPException(status_code=404, detail="Approval request not found")
        
        return ApprovalResponse.from_orm(approval)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get approval", approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get approval request")


@router.put("/{approval_id}", response_model=ApprovalResponse)
async def update_approval_request(
    approval_id: str,
    approval_update: ApprovalUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Update approval request."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        updated_approval = await approval_service.update_approval_request(approval_id, approval_update)
        
        if not updated_approval:
            raise HTTPException(status_code=404, detail="Approval request not found")
        
        logger.info("Approval request updated", approval_id=approval_id)
        
        return ApprovalResponse.from_orm(updated_approval)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update approval request", approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update approval request")


@router.post("/{approval_id}/approve")
async def approve_request(
    approval_id: str,
    approver_id: str,
    background_tasks: BackgroundTasks,
    comments: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Approve an approval request."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        approved_approval = await approval_service.approve_request(approval_id, approver_id, comments)
        
        if not approved_approval:
            raise HTTPException(status_code=404, detail="Approval request not found")
        
        # Trigger approval approved event in background
        background_tasks.add_task(
            trigger_approval_approved_event,
            approval_id=approval_id,
            approver_id=approver_id,
            tenant_id=tenant_id
        )
        
        logger.info("Approval request approved", approval_id=approval_id, approver_id=approver_id)
        
        return {"message": "Approval request approved successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to approve request", approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to approve request")


async def trigger_approval_approved_event(approval_id: str, approver_id: str, tenant_id: str):
    """Trigger approval approved event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="approval_approved",
            data={"approval_id": approval_id, "approver_id": approver_id},
            entity_type="approval",
            entity_id=approval_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger approval approved event", approval_id=approval_id, error=str(e))


@router.post("/{approval_id}/reject")
async def reject_request(
    approval_id: str,
    approver_id: str,
    reason: str,
    background_tasks: BackgroundTasks,
    comments: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Reject an approval request."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        rejected_approval = await approval_service.reject_request(approval_id, approver_id, reason, comments)
        
        if not rejected_approval:
            raise HTTPException(status_code=404, detail="Approval request not found")
        
        # Trigger approval rejected event in background
        background_tasks.add_task(
            trigger_approval_rejected_event,
            approval_id=approval_id,
            approver_id=approver_id,
            reason=reason,
            tenant_id=tenant_id
        )
        
        logger.info("Approval request rejected", approval_id=approval_id, approver_id=approver_id, reason=reason)
        
        return {"message": "Approval request rejected successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to reject request", approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to reject request")


async def trigger_approval_rejected_event(approval_id: str, approver_id: str, reason: str, tenant_id: str):
    """Trigger approval rejected event."""
    try:
        from app.events.event_bus import EventBus
        
        event_bus = EventBus()
        await event_bus.publish(
            event_type="approval_rejected",
            data={"approval_id": approval_id, "approver_id": approver_id, "reason": reason},
            entity_type="approval",
            entity_id=approval_id,
            source="api",
            tenant_id=tenant_id
        )
        
    except Exception as e:
        logger.error("Failed to trigger approval rejected event", approval_id=approval_id, error=str(e))


@router.delete("/{approval_id}")
async def delete_approval_request(
    approval_id: str,
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Delete approval request."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        success = await approval_service.delete_approval_request(approval_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Approval request not found")
        
        logger.info("Approval request deleted", approval_id=approval_id)
        
        return {"message": "Approval request deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete approval request", approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete approval request")


@router.get("/stats/summary", response_model=ApprovalStatsResponse)
async def get_approval_stats(
    from_date: Optional[datetime] = Query(None, description="Stats from this date"),
    to_date: Optional[datetime] = Query(None, description="Stats to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get approval statistics."""
    try:
        approval_service = ApprovalService(db, tenant_id)
        stats = await approval_service.get_approval_stats(from_date, to_date)
        
        return ApprovalStatsResponse(
            total_requests=stats["total_requests"],
            approved_requests=stats["approved_requests"],
            rejected_requests=stats["rejected_requests"],
            pending_requests=stats["pending_requests"],
            average_approval_time_hours=stats["average_approval_time_hours"],
            approval_types=stats["approval_types"],
            from_date=from_date,
            to_date=to_date
        )
        
    except Exception as e:
        logger.error("Failed to get approval stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get approval statistics")
