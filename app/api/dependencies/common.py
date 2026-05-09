"""
Common API dependencies.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_async_session
from app.infrastructure.logging import get_logger

logger = get_logger()
security = HTTPBearer(auto_error=False)


async def get_db() -> AsyncSession:
    """Get database session."""
    async with get_async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def get_current_tenant(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """Get current tenant from request state."""
    # In a real implementation, this would extract tenant from JWT token
    # For now, we'll use a simple approach with request state
    import contextvars
    
    # Get tenant from context (set by middleware)
    tenant_context = contextvars.copy_context().get("tenant_id", "default")
    
    if not tenant_context:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tenant ID required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tenant_context


async def get_optional_tenant(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[str]:
    """Get optional tenant from request state."""
    import contextvars
    
    # Get tenant from context (set by middleware)
    tenant_context = contextvars.copy_context().get("tenant_id", "default")
    
    return tenant_context


async def validate_tenant_access(
    tenant_id: str = Depends(get_current_tenant),
    resource_tenant_id: Optional[str] = None
) -> str:
    """Validate tenant access to resource."""
    if resource_tenant_id and resource_tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: resource belongs to different tenant"
        )
    
    return tenant_id


def require_permissions(required_permissions: list):
    """Dependency to check user permissions."""
    async def permission_checker(
        tenant_id: str = Depends(get_current_tenant)
    ) -> str:
        # In a real implementation, this would check user permissions
        # For now, we'll assume all users have all permissions
        return tenant_id
    
    return permission_checker


async def get_pagination_params(
    limit: int = 50,
    offset: int = 0
) -> dict:
    """Get and validate pagination parameters."""
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 1000"
        )
    
    if offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Offset must be non-negative"
        )
    
    return {"limit": limit, "offset": offset}


async def get_date_range_params(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> dict:
    """Get and validate date range parameters."""
    from datetime import datetime
    
    result = {}
    
    if from_date:
        try:
            result["from_date"] = datetime.fromisoformat(from_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid from_date format. Use ISO 8601 format."
            )
    
    if to_date:
        try:
            result["to_date"] = datetime.fromisoformat(to_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid to_date format. Use ISO 8601 format."
            )
    
    # Validate date range
    if result.get("from_date") and result.get("to_date"):
        if result["from_date"] > result["to_date"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="from_date must be before to_date"
            )
    
    return result
