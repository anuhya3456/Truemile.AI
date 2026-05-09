"""
API dependencies package.
"""
from app.api.dependencies.common import get_db, get_current_tenant, get_pagination_params

__all__ = ["get_db", "get_current_tenant", "get_pagination_params"]
