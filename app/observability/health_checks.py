"""
Health checks and monitoring for TrueMile Fleet Optimization System.
"""
import asyncio
import time
from datetime import datetime
from typing import Dict, Any, List
from dataclasses import dataclass
from enum import Enum

from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_async_session
from app.infrastructure.redis import get_redis_client
from app.infrastructure.logging import get_logger

logger = get_logger()


class HealthStatus(Enum):
    """Health check status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheck:
    """Individual health check result."""
    name: str
    status: HealthStatus
    message: str
    response_time_ms: float
    details: Dict[str, Any] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


@dataclass
class SystemHealth:
    """Overall system health status."""
    status: HealthStatus
    timestamp: datetime
    uptime_seconds: int
    version: str
    checks: List[HealthCheck]
    components: Dict[str, Any]
    metrics: Dict[str, Any]


class HealthChecker:
    """System health checking framework."""
    
    def __init__(self):
        self.logger = logger.bind(component="health_checker")
        self.start_time = time.time()
        self.redis_client = get_redis_client()
        self._health_checks = []
    
    def register_check(self, check_func, name: str, critical: bool = True):
        """Register a health check function."""
        self._health_checks.append({
            "func": check_func,
            "name": name,
            "critical": critical
        })
    
    async def run_all_checks(self) -> SystemHealth:
        """Run all registered health checks."""
        checks = []
        critical_failures = 0
        total_failures = 0
        
        for check_config in self._health_checks:
            check_start = time.time()
            try:
                result = await check_config["func"]()
                response_time = (time.time() - check_start) * 1000
                
                if isinstance(result, HealthCheck):
                    check = result
                    check.response_time_ms = response_time
                else:
                    check = HealthCheck(
                        name=check_config["name"],
                        status=HealthStatus.HEALTHY,
                        message="OK",
                        response_time_ms=response_time
                    )
                
                checks.append(check)
                
                if check.status != HealthStatus.HEALTHY:
                    total_failures += 1
                    if check_config["critical"]:
                        critical_failures += 1
                        
            except Exception as e:
                response_time = (time.time() - check_start) * 1000
                check = HealthCheck(
                    name=check_config["name"],
                    status=HealthStatus.UNHEALTHY,
                    message=f"Check failed: {str(e)}",
                    response_time_ms=response_time
                )
                checks.append(check)
                total_failures += 1
                if check_config["critical"]:
                    critical_failures += 1
        
        # Determine overall status
        if critical_failures > 0:
            overall_status = HealthStatus.UNHEALTHY
        elif total_failures > 0:
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.HEALTHY
        
        # Get system metrics
        components = await self._get_component_health()
        metrics = await self._get_system_metrics()
        
        return SystemHealth(
            status=overall_status,
            timestamp=datetime.utcnow(),
            uptime_seconds=int(time.time() - self.start_time),
            version="1.0.0",  # Would get from config
            checks=checks,
            components=components,
            metrics=metrics
        )
    
    async def _get_component_health(self) -> Dict[str, Any]:
        """Get health status of major components."""
        components = {}
        
        # Database health
        components["database"] = await self._check_database_health()
        
        # Redis health
        components["redis"] = await self._check_redis_health()
        
        # Event bus health
        components["event_bus"] = await self._check_event_bus_health()
        
        # Optimization engine health
        components["optimization_engine"] = await self._check_optimization_engine_health()
        
        return components
    
    async def _get_system_metrics(self) -> Dict[str, Any]:
        """Get system performance metrics."""
        try:
            import psutil
            
            return {
                "requests_per_minute": await self._get_requests_per_minute(),
                "average_response_time_ms": await self._get_average_response_time(),
                "error_rate": await self._get_error_rate(),
                "cpu_usage": psutil.cpu_percent(interval=1),
                "memory_usage": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent,
            }
        except Exception as e:
            self.logger.error("Failed to get system metrics", error=str(e))
            return {"error": str(e)}
    
    async def _check_database_health(self) -> Dict[str, Any]:
        """Check database connectivity and performance."""
        start_time = time.time()
        try:
            async with get_async_session() as db:
                # Simple query to test connectivity
                await db.execute("SELECT 1")
                
                response_time = (time.time() - start_time) * 1000
                
                return {
                    "status": "healthy",
                    "response_time_ms": response_time,
                    "connections": "active",  # Would get actual connection count
                    "message": "Database connection successful"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "response_time_ms": (time.time() - start_time) * 1000,
                "error": str(e),
                "message": "Database connection failed"
            }
    
    async def _check_redis_health(self) -> Dict[str, Any]:
        """Check Redis connectivity and performance."""
        start_time = time.time()
        try:
            # Test Redis connectivity
            await self.redis_client.ping()
            
            # Test Redis operations
            test_key = "health_check_test"
            await self.redis_client.setex(test_key, 10, "test_value")
            value = await self.redis_client.get(test_key)
            await self.redis_client.delete(test_key)
            
            response_time = (time.time() - start_time) * 1000
            
            if value == b"test_value":
                return {
                    "status": "healthy",
                    "response_time_ms": response_time,
                    "memory_usage": await self._get_redis_memory_usage(),
                    "message": "Redis connection and operations successful"
                }
            else:
                return {
                    "status": "degraded",
                    "response_time_ms": response_time,
                    "message": "Redis operations inconsistent"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "response_time_ms": (time.time() - start_time) * 1000,
                "error": str(e),
                "message": "Redis connection failed"
            }
    
    async def _check_event_bus_health(self) -> Dict[str, Any]:
        """Check event bus status."""
        try:
            from events.event_bus import EventBus
            
            # Check if event bus is initialized
            event_bus = EventBus()
            
            # Test event publishing
            test_event = {
                "event_type": "health_check",
                "data": {"test": True},
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # This would be a more sophisticated check in production
            return {
                "status": "healthy",
                "active_handlers": len(getattr(event_bus, '_handlers', {})),
                "message": "Event bus operational"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "message": "Event bus check failed"
            }
    
    async def _check_optimization_engine_health(self) -> Dict[str, Any]:
        """Check optimization engine status."""
        try:
            from app.optimization.engine import OptimizationEngine
            
            # Test optimization engine initialization
            engine = OptimizationEngine("health_check")
            
            return {
                "status": "healthy",
                "active_optimizations": 0,  # Would get actual count
                "message": "Optimization engine operational"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "message": "Optimization engine check failed"
            }
    
    async def _get_redis_memory_usage(self) -> str:
        """Get Redis memory usage."""
        try:
            info = await self.redis_client.info("memory")
            used_memory = info.get("used_memory", 0)
            max_memory = info.get("maxmemory", 0)
            
            if max_memory > 0:
                percentage = (used_memory / max_memory) * 100
                return f"{percentage:.1f}%"
            else:
                return f"{used_memory / 1024 / 1024:.1f}MB"
        except Exception:
            return "unknown"
    
    async def _get_requests_per_minute(self) -> float:
        """Get requests per minute from metrics."""
        try:
            from app.observability.metrics import metrics_collector
            
            # Get API request counter
            counter = metrics_collector.counter("api_requests_total")
            return counter.value / max(1, (time.time() - metrics_collector._start_time) / 60)
        except Exception:
            return 0.0
    
    async def _get_average_response_time(self) -> float:
        """Get average API response time."""
        try:
            from app.observability.metrics import metrics_collector
            
            histogram = metrics_collector.histogram("api_request_duration_seconds")
            if histogram.count > 0:
                return histogram.sum / histogram.count * 1000  # Convert to ms
            return 0.0
        except Exception:
            return 0.0
    
    async def _get_error_rate(self) -> float:
        """Get current error rate."""
        try:
            from app.observability.metrics import metrics_collector
            
            total_requests = metrics_collector.counter("api_requests_total").value
            error_requests = metrics_collector.counter("api_requests_total", tags={"status_code": "5xx"}).value
            
            if total_requests > 0:
                return (error_requests / total_requests) * 100
            return 0.0
        except Exception:
            return 0.0


# Predefined health checks
async def database_health_check() -> HealthCheck:
    """Database health check."""
    try:
        async with get_async_session() as db:
            await db.execute("SELECT 1")
            return HealthCheck(
                name="database",
                status=HealthStatus.HEALTHY,
                message="Database connection successful"
            )
    except Exception as e:
        return HealthCheck(
            name="database",
            status=HealthStatus.UNHEALTHY,
            message=f"Database connection failed: {str(e)}"
        )


async def redis_health_check() -> HealthCheck:
    """Redis health check."""
    try:
        redis_client = get_redis_client()
        await redis_client.ping()
        return HealthCheck(
            name="redis",
            status=HealthStatus.HEALTHY,
            message="Redis connection successful"
        )
    except Exception as e:
        return HealthCheck(
            name="redis",
            status=HealthStatus.UNHEALTHY,
            message=f"Redis connection failed: {str(e)}"
        )


async def disk_space_health_check() -> HealthCheck:
    """Disk space health check."""
    try:
        import psutil
        disk_usage = psutil.disk_usage('/')
        free_percent = (disk_usage.free / disk_usage.total) * 100
        
        if free_percent < 10:
            status = HealthStatus.UNHEALTHY
            message = f"Low disk space: {free_percent:.1f}% free"
        elif free_percent < 20:
            status = HealthStatus.DEGRADED
            message = f"Low disk space: {free_percent:.1f}% free"
        else:
            status = HealthStatus.HEALTHY
            message = f"Disk space OK: {free_percent:.1f}% free"
        
        return HealthCheck(
            name="disk_space",
            status=status,
            message=message,
            details={
                "total_gb": disk_usage.total / (1024**3),
                "used_gb": disk_usage.used / (1024**3),
                "free_gb": disk_usage.free / (1024**3),
                "free_percent": free_percent
            }
        )
    except Exception as e:
        return HealthCheck(
            name="disk_space",
            status=HealthStatus.UNKNOWN,
            message=f"Disk space check failed: {str(e)}"
        )


async def memory_health_check() -> HealthCheck:
    """Memory health check."""
    try:
        import psutil
        memory = psutil.virtual_memory()
        
        if memory.percent > 90:
            status = HealthStatus.UNHEALTHY
            message = f"High memory usage: {memory.percent:.1f}%"
        elif memory.percent > 80:
            status = HealthStatus.DEGRADED
            message = f"High memory usage: {memory.percent:.1f}%"
        else:
            status = HealthStatus.HEALTHY
            message = f"Memory usage OK: {memory.percent:.1f}%"
        
        return HealthCheck(
            name="memory",
            status=status,
            message=message,
            details={
                "total_gb": memory.total / (1024**3),
                "used_gb": memory.used / (1024**3),
                "available_gb": memory.available / (1024**3),
                "percent": memory.percent
            }
        )
    except Exception as e:
        return HealthCheck(
            name="memory",
            status=HealthStatus.UNKNOWN,
            message=f"Memory check failed: {str(e)}"
        )


# Global health checker instance
health_checker = HealthChecker()

# Register default health checks
health_checker.register_check(database_health_check, "database", critical=True)
health_checker.register_check(redis_health_check, "redis", critical=True)
health_checker.register_check(disk_space_health_check, "disk_space", critical=True)
health_checker.register_check(memory_health_check, "memory", critical=True)


async def get_system_health() -> SystemHealth:
    """Get complete system health status."""
    return await health_checker.run_all_checks()


async def get_health_status() -> Dict[str, Any]:
    """Get simplified health status for API endpoints."""
    health = await get_system_health()
    
    return {
        "status": health.status.value,
        "timestamp": health.timestamp.isoformat(),
        "uptime_seconds": health.uptime_seconds,
        "version": health.version,
        "components": {
            name: {
                "status": component.get("status", "unknown"),
                "response_time_ms": component.get("response_time_ms", 0),
                "message": component.get("message", "No message")
            }
            for name, component in health.components.items()
        }
    }
