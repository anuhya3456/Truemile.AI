"""
Metrics service for handling metrics operations.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc

from app.models.fleet import Fleet, Driver, Truck
from app.models.operations import Load, Assignment
from app.models.workflows import OptimizationRun, Workflow, Approval
from app.infrastructure.logging import get_logger

logger = get_logger()


class MetricsService:
    """Service for metrics operations."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def get_system_metrics(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get system-level metrics."""
        try:
            # Mock system metrics (would be calculated from actual data)
            return {
                "uptime_seconds": 86400,  # 24 hours
                "total_events_processed": 1250,
                "active_workflows": 3,
                "system_uptime_seconds": 86400,
                "average_optimization_time": 3.2,
                "error_rate": 0.02,
                "throughput": 45.5,
                "components": {
                    "database": {
                        "status": "healthy",
                        "response_time_ms": 15.2,
                        "message": "Database connection successful"
                    },
                    "redis": {
                        "status": "healthy",
                        "response_time_ms": 2.1,
                        "message": "Redis connection successful"
                    },
                    "event_bus": {
                        "status": "healthy",
                        "response_time_ms": 1.5,
                        "message": "Event bus operational"
                    },
                    "optimization_engine": {
                        "status": "healthy",
                        "response_time_ms": 45.8,
                        "message": "Optimization engine operational"
                    }
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to get system metrics", error=str(e))
            raise
    
    async def get_fleet_metrics(
        self,
        fleet_id: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Get fleet-specific metrics."""
        try:
            if not db:
                # Return mock data if no database available
                return {
                    "total_trucks": 50,
                    "available_trucks": 35,
                    "total_drivers": 45,
                    "available_drivers": 32,
                    "active_assignments": 15,
                    "utilization_rate": 70.0,
                    "on_time_performance": 92.5,
                    "revenue_per_mile": 2.45,
                    "deadhead_percentage": 12.3
                }
            
            # Get fleet metrics from database
            fleet_stmt = select(Fleet).where(
                and_(
                    Fleet.id == fleet_id,
                    Fleet.tenant_id == self.tenant_id
                )
            )
            fleet_result = await db.execute(fleet_stmt)
            fleet = fleet_result.scalar_one_or_none()
            
            if not fleet:
                raise ValueError("Fleet not found")
            
            # Get truck metrics
            truck_count_stmt = select(func.count(Truck.id)).where(
                and_(
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id
                )
            )
            truck_count_result = await db.execute(truck_count_stmt)
            total_trucks = truck_count_result.scalar()
            
            available_truck_stmt = select(func.count(Truck.id)).where(
                and_(
                    Truck.fleet_id == fleet_id,
                    Truck.tenant_id == self.tenant_id,
                    Truck.available == True
                )
            )
            available_truck_result = await db.execute(available_truck_stmt)
            available_trucks = available_truck_result.scalar()
            
            # Get driver metrics
            driver_count_stmt = select(func.count(Driver.id)).where(
                and_(
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id
                )
            )
            driver_count_result = await db.execute(driver_count_stmt)
            total_drivers = driver_count_result.scalar()
            
            available_driver_stmt = select(func.count(Driver.id)).where(
                and_(
                    Driver.fleet_id == fleet_id,
                    Driver.tenant_id == self.tenant_id,
                    Driver.available == True
                )
            )
            available_driver_result = await db.execute(available_driver_stmt)
            available_drivers = available_driver_result.scalar()
            
            # Calculate metrics
            utilization_rate = ((total_trucks - available_trucks) / total_trucks * 100) if total_trucks > 0 else 0
            active_assignments = total_trucks - available_trucks
            
            return {
                "total_trucks": total_trucks,
                "available_trucks": available_trucks,
                "total_drivers": total_drivers,
                "available_drivers": available_drivers,
                "active_assignments": active_assignments,
                "utilization_rate": utilization_rate,
                "on_time_performance": 92.5,  # Mock value
                "revenue_per_mile": 2.45,  # Mock value
                "deadhead_percentage": 12.3  # Mock value
            }
            
        except Exception as e:
            self.logger.error("Failed to get fleet metrics", fleet_id=fleet_id, error=str(e))
            raise
    
    async def get_dashboard_metrics(
        self,
        fleet_id: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Get dashboard metrics for UI."""
        try:
            # Mock dashboard metrics
            return {
                "summary": {
                    "total_revenue": 125000.00,
                    "total_loads": 156,
                    "active_assignments": 45,
                    "on_time_rate": 92.5
                },
                "performance": {
                    "revenue_per_mile": 2.45,
                    "utilization_rate": 78.3,
                    "deadhead_percentage": 12.3,
                    "average_load_time": 23.5
                },
                "operations": {
                    "pending_approvals": 3,
                    "active_workflows": 5,
                    "system_alerts": 1,
                    "upcoming_maintenance": 8
                },
                "trends": {
                    "revenue_trend": "up",
                    "utilization_trend": "stable",
                    "on_time_trend": "up",
                    "efficiency_trend": "up"
                },
                "alerts": [
                    {
                        "id": "alert_1",
                        "type": "warning",
                        "message": "Driver HOS approaching limit",
                        "entity_id": "driver_123"
                    }
                ]
            }
            
        except Exception as e:
            self.logger.error("Failed to get dashboard metrics", error=str(e))
            raise
    
    async def get_alerts(
        self,
        severity: Optional[str] = None,
        alert_type: Optional[str] = None,
        active_only: bool = True,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get system alerts."""
        try:
            # Mock alerts
            alerts = [
                {
                    "id": "alert_1",
                    "type": "hos_violation",
                    "severity": "high",
                    "message": "Driver HOS approaching limit",
                    "entity_id": "driver_123",
                    "entity_type": "driver",
                    "created_at": datetime.utcnow() - timedelta(hours=1),
                    "active": True
                },
                {
                    "id": "alert_2",
                    "type": "maintenance_due",
                    "severity": "medium",
                    "message": "Truck maintenance due soon",
                    "entity_id": "truck_456",
                    "entity_type": "truck",
                    "created_at": datetime.utcnow() - timedelta(hours=3),
                    "active": True
                }
            ]
            
            # Filter alerts
            filtered_alerts = alerts
            if severity:
                filtered_alerts = [a for a in filtered_alerts if a["severity"] == severity]
            if alert_type:
                filtered_alerts = [a for a in filtered_alerts if a["type"] == alert_type]
            if active_only:
                filtered_alerts = [a for a in filtered_alerts if a["active"]]
            
            # Paginate
            total_count = len(filtered_alerts)
            paginated_alerts = filtered_alerts[offset:offset + limit]
            
            severity_counts = {}
            for alert in alerts:
                severity_counts[alert["severity"]] = severity_counts.get(alert["severity"], 0) + 1
            
            return {
                "alerts": paginated_alerts,
                "total_count": total_count,
                "severity_counts": severity_counts,
                "limit": limit,
                "offset": offset
            }
            
        except Exception as e:
            self.logger.error("Failed to get alerts", error=str(e))
            raise
    
    async def get_performance_metrics(
        self,
        metric_type: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get performance metrics."""
        try:
            # Mock performance metrics
            return {
                "performance": {
                    "api_response_time": {
                        "current": 125.5,
                        "average": 118.2,
                        "p95": 245.8,
                        "p99": 456.3
                    },
                    "optimization_time": {
                        "current": 3.2,
                        "average": 3.8,
                        "p95": 6.5,
                        "p99": 12.3
                    },
                    "event_processing": {
                        "current": 45.2,
                        "average": 42.1,
                        "p95": 78.9,
                        "p99": 125.6
                    }
                },
                "benchmarks": {
                    "api_response_time_target": 200.0,
                    "optimization_time_target": 5.0,
                    "event_processing_target": 100.0
                },
                "trends": {
                    "api_performance": "improving",
                    "optimization_performance": "stable",
                    "event_processing": "improving"
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to get performance metrics", error=str(e))
            raise
    
    async def get_optimization_metrics(
        self,
        optimization_type: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Get optimization metrics."""
        try:
            # Mock optimization metrics
            return {
                "optimization": {
                    "total_runs": 156,
                    "successful_runs": 148,
                    "failed_runs": 8,
                    "success_rate": 94.9
                },
                "performance": {
                    "average_execution_time": 3.2,
                    "average_recommendations": 5.6,
                    "acceptance_rate": 78.3
                },
                "scoring": {
                    "average_score": 82.5,
                    "score_distribution": {
                        "90-100": 45,
                        "80-89": 67,
                        "70-79": 34,
                        "60-69": 8,
                        "50-59": 2
                    }
                },
                "recommendations": {
                    "total_generated": 873,
                    "total_applied": 684,
                    "application_rate": 78.3,
                    "average_improvement": 12.5
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to get optimization metrics", error=str(e))
            raise
    
    async def get_event_metrics(
        self,
        event_type: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Get event processing metrics."""
        try:
            # Mock event metrics
            return {
                "events": {
                    "total_events": 1250,
                    "processed_events": 1235,
                    "failed_events": 15,
                    "processing_rate": 98.8
                },
                "processing": {
                    "average_processing_time": 45.2,
                    "p95_processing_time": 78.9,
                    "p99_processing_time": 125.6
                },
                "errors": {
                    "total_errors": 15,
                    "error_rate": 1.2,
                    "error_types": {
                        "validation_error": 8,
                        "processing_error": 4,
                        "system_error": 3
                    }
                },
                "throughput": {
                    "events_per_minute": 45.5,
                    "peak_throughput": 78.9,
                    "average_throughput": 42.1
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to get event metrics", error=str(e))
            raise
    
    async def get_workflow_metrics(
        self,
        workflow_type: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """Get workflow execution metrics."""
        try:
            # Mock workflow metrics
            return {
                "workflows": {
                    "total_executions": 89,
                    "completed_executions": 78,
                    "failed_executions": 6,
                    "cancelled_executions": 5,
                    "success_rate": 87.6
                },
                "execution": {
                    "average_execution_time": 125.5,
                    "p95_execution_time": 245.8,
                    "p99_execution_time": 456.3
                },
                "performance": {
                    "average_steps_per_workflow": 4.2,
                    "step_success_rate": 94.5,
                    "approval_rate": 78.3
                },
                "steps": {
                    "total_steps": 374,
                    "completed_steps": 354,
                    "failed_steps": 15,
                    "cancelled_steps": 5
                }
            }
            
        except Exception as e:
            self.logger.error("Failed to get workflow metrics", error=str(e))
            raise
    
    async def export_metrics(
        self,
        format: str = "json",
        metric_types: Optional[List[str]] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> str:
        """Export metrics in specified format."""
        try:
            # Get all metrics
            metrics_data = {
                "system": await self.get_system_metrics(from_date, to_date),
                "performance": await self.get_performance_metrics(None, from_date, to_date),
                "optimization": await self.get_optimization_metrics(None, from_date, to_date),
                "events": await self.get_event_metrics(None, from_date, to_date),
                "workflows": await self.get_workflow_metrics(None, from_date, to_date)
            }
            
            # Filter by metric types if specified
            if metric_types:
                filtered_data = {}
                for metric_type in metric_types:
                    if metric_type in metrics_data:
                        filtered_data[metric_type] = metrics_data[metric_type]
                metrics_data = filtered_data
            
            if format == "csv":
                # Convert to CSV format
                import json
                import csv
                import io
                
                output = io.StringIO()
                writer = csv.writer(output)
                
                # Write header
                writer.writerow(["metric_type", "metric_name", "value", "timestamp"])
                
                # Write data
                timestamp = datetime.utcnow().isoformat()
                for metric_type, metrics in metrics_data.items():
                    for metric_name, value in metrics.items():
                        if isinstance(value, (int, float)):
                            writer.writerow([metric_type, metric_name, value, timestamp])
                
                return output.getvalue()
            else:
                # Return JSON format
                return json.dumps(metrics_data, indent=2, default=str)
            
        except Exception as e:
            self.logger.error("Failed to export metrics", error=str(e))
            raise
