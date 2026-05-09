"""
Metrics collection and monitoring for TrueMile Fleet Optimization System.
"""
import time
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict, deque
import json

from app.infrastructure.logging import get_logger
from app.infrastructure.redis import get_redis_client

logger = get_logger()


@dataclass
class MetricPoint:
    """Single metric data point."""
    timestamp: datetime
    value: float
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class Counter:
    """Counter metric type."""
    name: str
    value: int = 0
    tags: Dict[str, str] = field(default_factory=dict)
    
    def inc(self, amount: int = 1):
        """Increment counter."""
        self.value += amount
    
    def reset(self):
        """Reset counter."""
        self.value = 0


@dataclass
class Gauge:
    """Gauge metric type."""
    name: str
    value: float = 0.0
    tags: Dict[str, str] = field(default_factory=dict)
    
    def set(self, value: float):
        """Set gauge value."""
        self.value = value
    
    def inc(self, amount: float = 1.0):
        """Increment gauge."""
        self.value += amount
    
    def dec(self, amount: float = 1.0):
        """Decrement gauge."""
        self.value -= amount


@dataclass
class Histogram:
    """Histogram metric type."""
    name: str
    buckets: Dict[float, int] = field(default_factory=dict)
    count: int = 0
    sum: float = 0.0
    tags: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize default buckets."""
        if not self.buckets:
            self.buckets = {
                0.1: 0, 0.5: 0, 1.0: 0, 2.5: 0, 5.0: 0,
                10.0: 0, 25.0: 0, 50.0: 0, 100.0: 0, float('inf'): 0
            }
    
    def observe(self, value: float):
        """Observe a value."""
        self.count += 1
        self.sum += value
        
        for bucket_limit in sorted(self.buckets.keys()):
            if value <= bucket_limit:
                self.buckets[bucket_limit] += 1
    
    def get_percentile(self, percentile: float) -> float:
        """Get percentile value."""
        if self.count == 0:
            return 0.0
        
        target_count = int(self.count * (percentile / 100))
        cumulative = 0
        
        for bucket_limit in sorted(self.buckets.keys()):
            cumulative += self.buckets[bucket_limit]
            if cumulative >= target_count:
                return bucket_limit
        
        return float('inf')


class MetricsCollector:
    """Central metrics collection system."""
    
    def __init__(self):
        self.logger = logger.bind(component="metrics_collector")
        self.counters: Dict[str, Counter] = {}
        self.gauges: Dict[str, Gauge] = {}
        self.histograms: Dict[str, Histogram] = {}
        self.time_series: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.redis_client = get_redis_client()
        self._start_time = time.time()
    
    def counter(self, name: str, tags: Dict[str, str] = None) -> Counter:
        """Get or create a counter."""
        key = self._make_key(name, tags)
        if key not in self.counters:
            self.counters[key] = Counter(name=name, tags=tags or {})
        return self.counters[key]
    
    def gauge(self, name: str, tags: Dict[str, str] = None) -> Gauge:
        """Get or create a gauge."""
        key = self._make_key(name, tags)
        if key not in self.gauges:
            self.gauges[key] = Gauge(name=name, tags=tags or {})
        return self.gauges[key]
    
    def histogram(self, name: str, tags: Dict[str, str] = None) -> Histogram:
        """Get or create a histogram."""
        key = self._make_key(name, tags)
        if key not in self.histograms:
            self.histograms[key] = Histogram(name=name, tags=tags or {})
        return self.histograms[key]
    
    def increment(self, name: str, value: int = 1, tags: Dict[str, str] = None):
        """Increment a counter."""
        counter = self.counter(name, tags)
        counter.inc(value)
    
    def set_gauge(self, name: str, value: float, tags: Dict[str, str] = None):
        """Set a gauge value."""
        gauge = self.gauge(name, tags)
        gauge.set(value)
    
    def observe_histogram(self, name: str, value: float, tags: Dict[str, str] = None):
        """Observe a histogram value."""
        histogram = self.histogram(name, tags)
        histogram.observe(value)
    
    def record_timing(self, name: str, duration: float, tags: Dict[str, str] = None):
        """Record timing as histogram."""
        self.observe_histogram(f"{name}_duration_seconds", duration, tags)
    
    def time_function(self, name: str, tags: Dict[str, str] = None):
        """Decorator to time function execution."""
        def decorator(func):
            if asyncio.iscoroutinefunction(func):
                async def async_wrapper(*args, **kwargs):
                    start_time = time.time()
                    try:
                        result = await func(*args, **kwargs)
                        self.increment(f"{name}_calls_total", tags=tags)
                        return result
                    except Exception as e:
                        self.increment(f"{name}_errors_total", tags=tags)
                        raise
                    finally:
                        duration = time.time() - start_time
                        self.record_timing(name, duration, tags)
                return async_wrapper
            else:
                def sync_wrapper(*args, **kwargs):
                    start_time = time.time()
                    try:
                        result = func(*args, **kwargs)
                        self.increment(f"{name}_calls_total", tags=tags)
                        return result
                    except Exception as e:
                        self.increment(f"{name}_errors_total", tags=tags)
                        raise
                    finally:
                        duration = time.time() - start_time
                        self.record_timing(name, duration, tags)
                return sync_wrapper
        return decorator
    
    def _make_key(self, name: str, tags: Dict[str, str] = None) -> str:
        """Create a unique key for metric with tags."""
        if not tags:
            return name
        tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
        return f"{name}{{{tag_str}}}"
    
    async def collect_all_metrics(self) -> Dict[str, Any]:
        """Collect all current metrics."""
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "uptime_seconds": time.time() - self._start_time,
            "counters": {},
            "gauges": {},
            "histograms": {},
        }
        
        # Collect counters
        for key, counter in self.counters.items():
            metrics["counters"][key] = {
                "name": counter.name,
                "value": counter.value,
                "tags": counter.tags,
            }
        
        # Collect gauges
        for key, gauge in self.gauges.items():
            metrics["gauges"][key] = {
                "name": gauge.name,
                "value": gauge.value,
                "tags": gauge.tags,
            }
        
        # Collect histograms
        for key, histogram in self.histograms.items():
            metrics["histograms"][key] = {
                "name": histogram.name,
                "count": histogram.count,
                "sum": histogram.sum,
                "buckets": histogram.buckets,
                "tags": histogram.tags,
                "percentiles": {
                    "p50": histogram.get_percentile(50),
                    "p95": histogram.get_percentile(95),
                    "p99": histogram.get_percentile(99),
                }
            }
        
        return metrics
    
    async def persist_metrics(self):
        """Persist metrics to Redis."""
        try:
            metrics = await self.collect_all_metrics()
            await self.redis_client.setex(
                "metrics:current",
                300,  # 5 minutes TTL
                json.dumps(metrics)
            )
            
            # Store time series data
            timestamp = int(time.time())
            for key, gauge in self.gauges.items():
                await self.redis_client.zadd(
                    f"timeseries:{key}",
                    {str(timestamp): gauge.value}
                )
                await self.redis_client.expire(f"timeseries:{key}", 86400)  # 24 hours
            
        except Exception as e:
            self.logger.error("Failed to persist metrics", error=str(e))
    
    async def get_time_series(self, metric_name: str, hours: int = 24) -> list:
        """Get time series data for a metric."""
        try:
            end_time = int(time.time())
            start_time = end_time - (hours * 3600)
            
            data = await self.redis_client.zrangebyscore(
                f"timeseries:{metric_name}",
                start_time,
                end_time,
                withscores=True
            )
            
            return [{"timestamp": int(ts), "value": float(value)} for value, ts in data]
        except Exception as e:
            self.logger.error("Failed to get time series", metric=metric_name, error=str(e))
            return []
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get comprehensive system metrics."""
        try:
            import psutil
            
            # System metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Application metrics
            current_metrics = await self.collect_all_metrics()
            
            return {
                "system": {
                    "cpu_percent": cpu_percent,
                    "memory_percent": memory.percent,
                    "memory_available_gb": memory.available / (1024**3),
                    "memory_used_gb": memory.used / (1024**3),
                    "disk_percent": disk.percent,
                    "disk_free_gb": disk.free / (1024**3),
                    "disk_used_gb": disk.used / (1024**3),
                },
                "application": {
                    "uptime_seconds": current_metrics["uptime_seconds"],
                    "total_counters": len(current_metrics["counters"]),
                    "total_gauges": len(current_metrics["gauges"]),
                    "total_histograms": len(current_metrics["histograms"]),
                },
                "counters": current_metrics["counters"],
                "gauges": current_metrics["gauges"],
                "histograms": current_metrics["histograms"],
            }
        except Exception as e:
            self.logger.error("Failed to get system metrics", error=str(e))
            return {"error": str(e)}


class BusinessMetrics:
    """Business-specific metrics for fleet operations."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.logger = logger.bind(component="business_metrics")
    
    def track_load_created(self, fleet_id: str, priority: str, revenue: float):
        """Track load creation."""
        self.metrics.increment("loads_created_total", tags={
            "fleet_id": fleet_id,
            "priority": priority
        })
        self.metrics.set_gauge("loads_created_revenue_total", revenue, tags={
            "fleet_id": fleet_id
        })
    
    def track_assignment_created(self, fleet_id: str, driver_id: str, truck_id: str):
        """Track assignment creation."""
        self.metrics.increment("assignments_created_total", tags={
            "fleet_id": fleet_id
        })
    
    def track_optimization_run(self, optimization_type: str, success: bool, duration: float):
        """Track optimization execution."""
        self.metrics.increment("optimization_runs_total", tags={
            "type": optimization_type,
            "success": str(success)
        })
        self.metrics.record_timing("optimization_run", duration, tags={
            "type": optimization_type
        })
    
    def track_workflow_execution(self, workflow_type: str, status: str, duration: float):
        """Track workflow execution."""
        self.metrics.increment("workflow_executions_total", tags={
            "type": workflow_type,
            "status": status
        })
        self.metrics.record_timing("workflow_execution", duration, tags={
            "type": workflow_type
        })
    
    def track_event_processing(self, event_type: str, status: str, duration: float):
        """Track event processing."""
        self.metrics.increment("events_processed_total", tags={
            "type": event_type,
            "status": status
        })
        self.metrics.record_timing("event_processing", duration, tags={
            "type": event_type
        })
    
    def track_api_request(self, endpoint: str, method: str, status_code: int, duration: float):
        """Track API requests."""
        self.metrics.increment("api_requests_total", tags={
            "endpoint": endpoint,
            "method": method,
            "status_code": str(status_code)
        })
        self.metrics.record_timing("api_request", duration, tags={
            "endpoint": endpoint,
            "method": method
        })
    
    def update_fleet_status(self, fleet_id: str, total_trucks: int, available_trucks: int,
                          total_drivers: int, available_drivers: int,
                          active_assignments: int):
        """Update fleet status metrics."""
        self.metrics.set_gauge("fleet_trucks_total", total_trucks, tags={
            "fleet_id": fleet_id
        })
        self.metrics.set_gauge("fleet_trucks_available", available_trucks, tags={
            "fleet_id": fleet_id
        })
        self.metrics.set_gauge("fleet_drivers_total", total_drivers, tags={
            "fleet_id": fleet_id
        })
        self.metrics.set_gauge("fleet_drivers_available", available_drivers, tags={
            "fleet_id": fleet_id
        })
        self.metrics.set_gauge("fleet_assignments_active", active_assignments, tags={
            "fleet_id": fleet_id
        })
        
        # Calculate utilization
        if total_trucks > 0:
            truck_utilization = ((total_trucks - available_trucks) / total_trucks) * 100
            self.metrics.set_gauge("fleet_truck_utilization_percent", truck_utilization, tags={
                "fleet_id": fleet_id
            })
        
        if total_drivers > 0:
            driver_utilization = ((total_drivers - available_drivers) / total_drivers) * 100
            self.metrics.set_gauge("fleet_driver_utilization_percent", driver_utilization, tags={
                "fleet_id": fleet_id
            })


class MetricsExporter:
    """Export metrics in various formats."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
    
    async def export_prometheus_format(self) -> str:
        """Export metrics in Prometheus format."""
        metrics_data = await self.metrics.collect_all_metrics()
        output = []
        
        # Export counters
        for key, counter in metrics_data["counters"].items():
            labels = ",".join(f'{k}="{v}"' for k, v in counter["tags"].items())
            output.append(f'# HELP {counter["name"]} {counter["name"]} counter')
            output.append(f'# TYPE {counter["name"]} counter')
            output.append(f'{counter["name"]}{{{labels}}} {counter["value"]}')
        
        # Export gauges
        for key, gauge in metrics_data["gauges"].items():
            labels = ",".join(f'{k}="{v}"' for k, v in gauge["tags"].items())
            output.append(f'# HELP {gauge["name"]} {gauge["name"]} gauge')
            output.append(f'# TYPE {gauge["name"]} gauge')
            output.append(f'{gauge["name"]}{{{labels}}} {gauge["value"]}')
        
        # Export histograms
        for key, histogram in metrics_data["histograms"].items():
            labels = ",".join(f'{k}="{v}"' for k, v in histogram["tags"].items())
            output.append(f'# HELP {histogram["name"]} {histogram["name"]} histogram')
            output.append(f'# TYPE {histogram["name"]} histogram')
            
            # Bucket counts
            for bucket, count in histogram["buckets"].items():
                if bucket == float('inf'):
                    bucket_label = 'le="+Inf"'
                else:
                    bucket_label = f'le="{bucket}"'
                output.append(f'{histogram["name"]}_bucket{{{labels},{bucket_label}}} {count}')
            
            # Count and sum
            output.append(f'{histogram["name"]}_count{{{labels}}} {histogram["count"]}')
            output.append(f'{histogram["name"]}_sum{{{labels}}} {histogram["sum"]}')
        
        return "\n".join(output)
    
    async def export_json_format(self) -> str:
        """Export metrics in JSON format."""
        metrics_data = await self.metrics.collect_all_metrics()
        return json.dumps(metrics_data, indent=2)


# Global metrics instance
metrics_collector = MetricsCollector()
business_metrics = BusinessMetrics(metrics_collector)
metrics_exporter = MetricsExporter(metrics_collector)


# Background task to persist metrics
async def metrics_persistence_task():
    """Background task to persist metrics periodically."""
    while True:
        try:
            await metrics_collector.persist_metrics()
            await asyncio.sleep(60)  # Persist every minute
        except Exception as e:
            logger.error("Metrics persistence task failed", error=str(e))
            await asyncio.sleep(60)


# Decorator for easy metrics collection
def track_api_metrics(endpoint: str, method: str = "GET"):
    """Decorator to track API metrics."""
    def decorator(func):
        if asyncio.iscoroutinefunction(func):
            async def wrapper(*args, **kwargs):
                start_time = time.time()
                status_code = 200
                try:
                    result = await func(*args, **kwargs)
                    return result
                except Exception as e:
                    status_code = 500
                    raise
                finally:
                    duration = time.time() - start_time
                    business_metrics.track_api_request(endpoint, method, status_code, duration)
            return wrapper
        else:
            def sync_wrapper(*args, **kwargs):
                start_time = time.time()
                status_code = 200
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    status_code = 500
                    raise
                finally:
                    duration = time.time() - start_time
                    business_metrics.track_api_request(endpoint, method, status_code, duration)
            return sync_wrapper
    return decorator
