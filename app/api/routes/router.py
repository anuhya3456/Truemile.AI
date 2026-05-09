"""
Main API router that includes all route modules.
"""
from fastapi import APIRouter

from app.api.routes import events, optimization, fleet, loads, approvals, workflows, metrics

# Create main API router
router = APIRouter()

# Include all sub-routers
router.include_router(events.router, prefix="/events", tags=["events"])
router.include_router(optimization.router, prefix="/optimization", tags=["optimization"])
router.include_router(fleet.router, prefix="/fleet", tags=["fleet"])
router.include_router(loads.router, prefix="/loads", tags=["loads"])
router.include_router(approvals.router, prefix="/approvals", tags=["approvals"])
router.include_router(workflows.router, prefix="/workflows", tags=["workflows"])
router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
