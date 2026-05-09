"""
Approval service for handling approval operations.
"""
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.workflows import Approval
from app.schemas.approvals import ApprovalCreate, ApprovalUpdate
from app.infrastructure.logging import get_logger

logger = get_logger()


class ApprovalService:
    """Service for approval operations."""
    
    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def create_approval_request(self, approval_data: ApprovalCreate) -> Approval:
        """Create a new approval request."""
        try:
            approval = Approval(
                approval_type=approval_data.approval_type,
                title=approval_data.title,
                description=approval_data.description,
                request_data=approval_data.request_data,
                requester_id="system",  # Would come from authentication
                status="pending",
                priority=approval_data.priority,
                required_approvers=approval_data.required_approvers,
                current_approvers=0,
                due_date=approval_data.due_date,
                tenant_id=self.tenant_id,
                created_at=datetime.utcnow()
            )
            
            self.db.add(approval)
            await self.db.flush()
            
            self.logger.info(
                "Approval request created",
                approval_id=approval.id,
                approval_type=approval_data.approval_type
            )
            
            return approval
            
        except Exception as e:
            self.logger.error("Failed to create approval request", error=str(e))
            raise
    
    async def get_approval(self, approval_id: str) -> Optional[Approval]:
        """Get approval request by ID."""
        try:
            stmt = select(Approval).where(
                and_(
                    Approval.id == approval_id,
                    Approval.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            approval = result.scalar_one_or_none()
            
            return approval
            
        except Exception as e:
            self.logger.error("Failed to get approval", approval_id=approval_id, error=str(e))
            raise
    
    async def list_approvals(
        self,
        approval_type: Optional[str] = None,
        status: Optional[str] = None,
        requester_id: Optional[str] = None,
        approver_id: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Approval], int]:
        """List approval requests with filtering."""
        try:
            conditions = [Approval.tenant_id == self.tenant_id]
            
            if approval_type:
                conditions.append(Approval.approval_type == approval_type)
            
            if status:
                conditions.append(Approval.status == status)
            
            if requester_id:
                conditions.append(Approval.requester_id == requester_id)
            
            if approver_id:
                # This would filter by approver in a real implementation
                pass
            
            if from_date:
                conditions.append(Approval.created_at >= from_date)
            
            if to_date:
                conditions.append(Approval.created_at <= to_date)
            
            # Get total count
            count_stmt = select(func.count(Approval.id)).where(and_(*conditions))
            count_result = await self.db.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Get approvals
            stmt = (
                select(Approval)
                .where(and_(*conditions))
                .order_by(desc(Approval.created_at))
                .limit(limit)
                .offset(offset)
            )
            
            result = await self.db.execute(stmt)
            approvals = result.scalars().all()
            
            return list(approvals), total_count
            
        except Exception as e:
            self.logger.error("Failed to list approvals", error=str(e))
            raise
    
    async def get_pending_approvals(
        self,
        approver_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[Approval], int]:
        """Get pending approval requests."""
        return await self.list_approvals(
            status="pending",
            approver_id=approver_id,
            limit=limit,
            offset=offset
        )
    
    async def update_approval_request(self, approval_id: str, approval_update: ApprovalUpdate) -> Optional[Approval]:
        """Update approval request."""
        try:
            stmt = select(Approval).where(
                and_(
                    Approval.id == approval_id,
                    Approval.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            approval = result.scalar_one_or_none()
            
            if approval:
                # Update fields
                if approval_update.title is not None:
                    approval.title = approval_update.title
                if approval_update.description is not None:
                    approval.description = approval_update.description
                if approval_update.priority is not None:
                    approval.priority = approval_update.priority
                if approval_update.due_date is not None:
                    approval.due_date = approval_update.due_date
                
                approval.updated_at = datetime.utcnow()
                await self.db.flush()
                
                self.logger.info("Approval request updated", approval_id=approval_id)
            
            return approval
            
        except Exception as e:
            self.logger.error("Failed to update approval request", approval_id=approval_id, error=str(e))
            raise
    
    async def approve_request(self, approval_id: str, approver_id: str, comments: Optional[str] = None) -> Optional[Approval]:
        """Approve an approval request."""
        try:
            stmt = select(Approval).where(
                and_(
                    Approval.id == approval_id,
                    Approval.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            approval = result.scalar_one_or_none()
            
            if approval:
                approval.status = "approved"
                approval.approved_by = approver_id
                approval.approved_at = datetime.utcnow()
                approval.current_approvers += 1
                approval.updated_at = datetime.utcnow()
                
                await self.db.flush()
                
                self.logger.info("Approval request approved", approval_id=approval_id, approver_id=approver_id)
            
            return approval
            
        except Exception as e:
            self.logger.error("Failed to approve request", approval_id=approval_id, error=str(e))
            raise
    
    async def reject_request(self, approval_id: str, approver_id: str, reason: str, comments: Optional[str] = None) -> Optional[Approval]:
        """Reject an approval request."""
        try:
            stmt = select(Approval).where(
                and_(
                    Approval.id == approval_id,
                    Approval.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            approval = result.scalar_one_or_none()
            
            if approval:
                approval.status = "rejected"
                approval.approved_by = approver_id
                approval.approved_at = datetime.utcnow()
                approval.updated_at = datetime.utcnow()
                
                # Store rejection reason in request_data
                if not approval.request_data:
                    approval.request_data = {}
                approval.request_data["rejection_reason"] = reason
                if comments:
                    approval.request_data["rejection_comments"] = comments
                
                await self.db.flush()
                
                self.logger.info("Approval request rejected", approval_id=approval_id, approver_id=approver_id, reason=reason)
            
            return approval
            
        except Exception as e:
            self.logger.error("Failed to reject request", approval_id=approval_id, error=str(e))
            raise
    
    async def delete_approval_request(self, approval_id: str) -> bool:
        """Delete approval request."""
        try:
            stmt = select(Approval).where(
                and_(
                    Approval.id == approval_id,
                    Approval.tenant_id == self.tenant_id
                )
            )
            
            result = await self.db.execute(stmt)
            approval = result.scalar_one_or_none()
            
            if approval:
                await self.db.delete(approval)
                await self.db.flush()
                
                self.logger.info("Approval request deleted", approval_id=approval_id)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error("Failed to delete approval request", approval_id=approval_id, error=str(e))
            raise
    
    async def get_approval_stats(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get approval statistics."""
        try:
            conditions = [Approval.tenant_id == self.tenant_id]
            
            if from_date:
                conditions.append(Approval.created_at >= from_date)
            
            if to_date:
                conditions.append(Approval.created_at <= to_date)
            
            # Total requests
            total_stmt = select(func.count(Approval.id)).where(and_(*conditions))
            total_result = await self.db.execute(total_stmt)
            total_requests = total_result.scalar()
            
            # Approved requests
            approved_conditions = conditions + [Approval.status == "approved"]
            approved_stmt = select(func.count(Approval.id)).where(and_(*approved_conditions))
            approved_result = await self.db.execute(approved_stmt)
            approved_requests = approved_result.scalar()
            
            # Rejected requests
            rejected_conditions = conditions + [Approval.status == "rejected"]
            rejected_stmt = select(func.count(Approval.id)).where(and_(*rejected_conditions))
            rejected_result = await self.db.execute(rejected_stmt)
            rejected_requests = rejected_result.scalar()
            
            # Pending requests
            pending_conditions = conditions + [Approval.status == "pending"]
            pending_stmt = select(func.count(Approval.id)).where(and_(*pending_conditions))
            pending_result = await self.db.execute(pending_stmt)
            pending_requests = pending_result.scalar()
            
            # Average approval time (mock calculation)
            average_approval_time_hours = 4.5  # Would be calculated from actual approval times
            
            # Approval types
            types_stmt = (
                select(Approval.approval_type, func.count(Approval.id))
                .where(and_(*conditions))
                .group_by(Approval.approval_type)
            )
            types_result = await self.db.execute(types_stmt)
            approval_types = dict(types_result.all())
            
            return {
                "total_requests": total_requests,
                "approved_requests": approved_requests,
                "rejected_requests": rejected_requests,
                "pending_requests": pending_requests,
                "average_approval_time_hours": average_approval_time_hours,
                "approval_types": approval_types
            }
            
        except Exception as e:
            self.logger.error("Failed to get approval stats", error=str(e))
            raise
