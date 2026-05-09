"""
Metrics API routes.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_current_tenant
from app.services.metrics_service import MetricsService
from app.observability.metrics import metrics_collector
from app.observability.health_checks import health_checker
from app.infrastructure.logging import get_logger

logger = get_logger()
router = APIRouter()


@router.get("/system")
async def get_system_metrics(
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get system-level metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        metrics = await metrics_service.get_system_metrics(from_date, to_date)
        
        return {
            "system": {
                "uptime_seconds": metrics["uptime_seconds"],
                "total_events_processed": metrics["total_events_processed"],
                "active_workflows": metrics["active_workflows"],
                "system_uptime_seconds": metrics["system_uptime_seconds"],
                "average_optimization_time": metrics["average_optimization_time"],
                "error_rate": metrics["error_rate"],
                "throughput": metrics["throughput"]
            },
            "components": {
                "database": metrics["components"]["database"],
                "redis": metrics["components"]["redis"],
                "event_bus": metrics["components"]["event_bus"],
                "optimization_engine": metrics["components"]["optimization_engine"]
            },
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get system metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get system metrics")


@router.get("/fleet/{fleet_id}")
async def get_fleet_metrics(
    fleet_id: str,
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get fleet-specific metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        metrics = await metrics_service.get_fleet_metrics(fleet_id, from_date, to_date, db)
        
        return {
            "fleet_id": fleet_id,
            "metrics": {
                "total_trucks": metrics["total_trucks"],
                "available_trucks": metrics["available_trucks"],
                "total_drivers": metrics["total_drivers"],
                "available_drivers": metrics["available_drivers"],
                "active_assignments": metrics["active_assignments"],
                "utilization_rate": metrics["utilization_rate"],
                "on_time_performance": metrics["on_time_performance"],
                "revenue_per_mile": metrics["revenue_per_mile"],
                "deadhead_percentage": metrics["deadhead_percentage"]
            },
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get fleet metrics", fleet_id=fleet_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get fleet metrics")


@router.get("/dashboard")
async def get_dashboard_metrics(
    fleet_id: Optional[str] = Query(None, description="Filter by fleet ID"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get dashboard metrics for UI."""
    try:
        metrics_service = MetricsService(tenant_id)
        dashboard_metrics = await metrics_service.get_dashboard_metrics(fleet_id, from_date, to_date, db)
        
        return {
            "summary": dashboard_metrics["summary"],
            "performance": dashboard_metrics["performance"],
            "operations": dashboard_metrics["operations"],
            "alerts": dashboard_metrics["alerts"],
            "trends": dashboard_metrics["trends"],
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get dashboard metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get dashboard metrics")


@router.get("/alerts")
async def get_alerts(
    severity: Optional[str] = Query(None, description="Filter by severity"),
    alert_type: Optional[str] = Query(None, description="Filter by alert type"),
    active_only: Optional[bool] = Query(True, description="Show only active alerts"),
    limit: int = Query(50, ge=1, le=500, description="Number of alerts to return"),
    offset: int = Query(0, ge=0, description="Number of alerts to skip"),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get system alerts."""
    try:
        metrics_service = MetricsService(tenant_id)
        alerts = await metrics_service.get_alerts(
            severity=severity,
            alert_type=alert_type,
            active_only=active_only,
            limit=limit,
            offset=offset
        )
        
        return {
            "alerts": alerts["alerts"],
            "total_count": alerts["total_count"],
            "severity_counts": alerts["severity_counts"],
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error("Failed to get alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get alerts")


@router.get("/performance")
async def get_performance_metrics(
    metric_type: Optional[str] = Query(None, description="Filter by metric type"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get performance metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        performance_metrics = await metrics_service.get_performance_metrics(
            metric_type=metric_type,
            from_date=from_date,
            to_date=to_date
        )
        
        return {
            "performance": performance_metrics["performance"],
            "benchmarks": performance_metrics["benchmarks"],
            "trends": performance_metrics["trends"],
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get performance metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get performance metrics")


@router.get("/health")
async def get_health_metrics(
    tenant_id: str = Depends(get_current_tenant)
):
    """Get health metrics."""
    try:
        health_status = await health_checker.run_all_checks()
        
        return {
            "status": health_status.status.value,
            "timestamp": health_status.timestamp.isoformat(),
            "uptime_seconds": health_status.uptime_seconds,
            "version": health_status.version,
            "components": {
                name: {
                    "status": component.get("status", "unknown"),
                    "response_time_ms": component.get("response_time_ms", 0),
                    "message": component.get("message", "No message"),
                    "details": component.get("details", {})
                }
                for name, component in health_status.components.items()
            },
            "checks": [
                {
                    "name": check.name,
                    "status": check.status.value,
                    "message": check.message,
                    "response_time_ms": check.response_time_ms,
                    "timestamp": check.timestamp.isoformat()
                }
                for check in health_status.checks
            ]
        }
        
    except Exception as e:
        logger.error("Failed to get health metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get health metrics")


@router.get("/optimization")
async def get_optimization_metrics(
    optimization_type: Optional[str] = Query(None, description="Filter by optimization type"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get optimization metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        optimization_metrics = await metrics_service.get_optimization_metrics(
            optimization_type=optimization_type,
            from_date=from_date,
            to_date=to_date,
            db=db
        )
        
        return {
            "optimization": optimization_metrics["optimization"],
            "performance": optimization_metrics["performance"],
            "scoring": optimization_metrics["scoring"],
            "recommendations": optimization_metrics["recommendations"],
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get optimization metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get optimization metrics")


@router.get("/events")
async def get_event_metrics(
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get event processing metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        event_metrics = await metrics_service.get_event_metrics(
            event_type=event_type,
            from_date=from_date,
            to_date=to_date,
            db=db
        )
        
        return {
            "events": event_metrics["events"],
            "processing": event_metrics["processing"],
            "errors": event_metrics["errors"],
            "throughput": event_metrics["throughput"],
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get event metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get event metrics")


@router.get("/workflows")
async def get_workflow_metrics(
    workflow_type: Optional[str] = Query(None, description="Filter by workflow type"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    db: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant)
):
    """Get workflow execution metrics."""
    try:
        metrics_service = MetricsService(tenant_id)
        workflow_metrics = await metrics_service.get_workflow_metrics(
            workflow_type=workflow_type,
            from_date=from_date,
            to_date=to_date,
            db=db
        )
        
        return {
            "workflows": workflow_metrics["workflows"],
            "execution": workflow_metrics["execution"],
            "performance": workflow_metrics["performance"],
            "steps": workflow_metrics["steps"],
            "from_date": from_date,
            "to_date": to_date
        }
        
    except Exception as e:
        logger.error("Failed to get workflow metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get workflow metrics")


@router.get("/prometheus")
async def get_prometheus_metrics(
    tenant_id: str = Depends(get_current_tenant)
):
    """Get Prometheus-compatible metrics."""
    try:
        return await metrics_collector.export_prometheus_format()
        
    except Exception as e:
        logger.error("Failed to get Prometheus metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to export metrics")


@router.get("/export")
async def export_metrics(
    format: str = Query("json", description="Export format (json, csv)"),
    metric_types: Optional[str] = Query(None, description="Comma-separated metric types"),
    from_date: Optional[datetime] = Query(None, description="Metrics from this date"),
    to_date: Optional[datetime] = Query(None, description="Metrics to this date"),
    tenant_id: str = Depends(get_current_tenant)
):
    """Export metrics in specified format."""
    try:
        metrics_service = MetricsService(tenant_id)
        
        # Parse metric types
        types = None
        if metric_types:
            types = [t.strip() for t in metric_types.split(",")]
        
        # Get metrics data
        data = await metrics_service.export_metrics(
            format=format,
            metric_types=types,
            from_date=from_date,
            to_date=to_date
        )
        
        if format == "csv":
            from fastapi.responses import PlainTextResponse
            return PlainTextResponse(
                content=data,
                headers={"Content-Disposition": "attachment; filename=metrics.csv"}
            )
        else:
            return data
        
    except Exception as e:
        logger.error("Failed to export metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to export metrics")
