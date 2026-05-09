"""
TrueMile Fleet Optimization System - Main FastAPI Application

ARCHITECTURE NOTES:
- This is a modular monolith designed for scalability and maintainability
- Event-driven architecture with loose coupling between components
- Multi-tenant isolation via tenant_id in all database queries
- Async/await throughout for non-blocking operations
- Structured logging with correlation IDs for debugging
- Prometheus metrics for observability

ENGINEERING TRADEOFFS:
- Monolith vs Microservices: Chose monolith for interview simplicity
- In-memory event bus vs Kafka: Simpler setup, sufficient for demo
- PostgreSQL vs NoSQL: Strong consistency needed for fleet operations
- FastAPI vs Flask: Modern async framework with automatic docs

SCALABILITY PATH:
1. Add Redis clustering for distributed caching
2. Replace in-memory event bus with Apache Kafka
3. Add read replicas for database scaling
4. Split into microservices as team grows
5. Add message queue for background processing
"""
from contextlib import asynccontextmanager
import logging
import asyncio

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.observability.metrics import metrics_collector, business_metrics
from app.observability.health_checks import health_checker
from app.infrastructure.database import init_db
from app.infrastructure.redis import init_redis
from app.infrastructure.logging import get_logger
from app.api.routes import router as api_router

logger = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    LIFECYCLE DESIGN:
    - Initialize database connections first (critical path)
    - Initialize Redis for caching and session management
    - Start background tasks for metrics persistence
    - Graceful shutdown with proper resource cleanup
    
    PRODUCTION CONSIDERATIONS:
    - Add health checks before marking as ready
    - Implement proper connection pooling
    - Add circuit breakers for external services
    - Consider startup probes for Kubernetes
    """
    # Startup
    logger.info("Starting TrueMile Fleet Optimization System")
    
    try:
        # Initialize database - Critical for all operations
        await init_db()
        logger.info("Database initialized")
        
        # Initialize Redis - Used for caching and session management
        # await init_redis()
        # logger.info("Redis initialized")
        
        # Start background metrics persistence task
        # DESIGN NOTE: Non-blocking task for metrics collection
        asyncio.create_task(metrics_persistence_task())
        logger.info("Metrics persistence started")
        
        logger.info("TrueMile Fleet Optimization System started successfully")
        
    except Exception as e:
        logger.error("Failed to start application", error=str(e))
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down TrueMile Fleet Optimization System")


# Create FastAPI application
app = FastAPI(
    title="TrueMile Fleet Optimization System",
    description="AI-powered trucking dispatch optimization platform",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Tenant isolation middleware
@app.middleware("http")
async def tenant_isolation_middleware(request: Request, call_next):
    """
    TENANT ISOLATION MIDDLEWARE:
    
    ARCHITECTURE PATTERN:
    - Multi-tenancy at the application layer
    - Tenant ID extracted from X-Tenant-ID header
    - All database queries filtered by tenant_id
    - Redis keys scoped by tenant_id
    
    SECURITY CONSIDERATIONS:
    - In production, validate tenant ID against JWT claims
    - Add rate limiting per tenant
    - Implement tenant-specific resource quotas
    - Add audit logging for tenant access
    
    PERFORMANCE NOTES:
    - Tenant context added to logger for debugging
    - Metrics tracked per tenant for billing/monitoring
    - Request timing measured for SLA monitoring
    """
    tenant_id = request.headers.get("X-Tenant-ID", "default")
    
    # Add tenant to request state for dependency injection
    request.state.tenant_id = tenant_id
    
    # Add tenant to logger context for debugging
    logger = get_logger().bind(tenant_id=tenant_id)
    
    # Track API metrics for monitoring and SLA
    start_time = asyncio.get_event_loop().time()
    
    try:
        response = await call_next(request)
        
        # Track request metrics for monitoring
        duration = asyncio.get_event_loop().time() - start_time
        business_metrics.track_api_request(
            endpoint=request.url.path,
            method=request.method,
            status_code=response.status_code,
            duration=duration
        )
        
        return response
        
    except Exception as e:
        # Track error metrics for monitoring
        duration = asyncio.get_event_loop().time() - start_time
        business_metrics.track_api_request(
            endpoint=request.url.path,
            method=request.method,
            status_code=500,
            duration=duration
        )
        raise


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions."""
    logger.error(
        "Unhandled exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        tenant_id=getattr(request.state, "tenant_id", "unknown")
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "request_id": id(request)
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """System health check."""
    try:
        health_status = await health_checker.run_all_checks()
        
        return {
            "status": health_status.status.value,
            "timestamp": health_status.timestamp.isoformat(),
            "service": "truemile-fleet-optimization",
            "version": "1.0.0",
            "uptime_seconds": health_status.uptime_seconds,
            "components": {
                name: {
                    "status": component.get("status", "unknown"),
                    "response_time_ms": component.get("response_time_ms", 0),
                    "message": component.get("message", "No message")
                }
                for name, component in health_status.components.items()
            }
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


# Metrics endpoint
@app.get("/metrics")
async def metrics_endpoint():
    """Prometheus-compatible metrics endpoint."""
    try:
        return await metrics_collector.export_prometheus_format()
    except Exception as e:
        logger.error("Metrics export failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to export metrics")


# Include API router
# DESIGN NOTE: All API routes are organized by functional domain
# - /api/v1/events - Event processing and management
# - /api/v1/optimization - Load assignment and fleet optimization
# - /api/v1/fleet - Fleet, truck, and driver management
# - /api/v1/loads - Load and assignment management
# - /api/v1/approvals - Human approval workflows
# - /api/v1/workflows - Workflow execution and monitoring
# - /api/v1/metrics - System and operational metrics
app.include_router(api_router, prefix="/api/v1", tags=["api"])


# Root endpoint
@app.get("/")
async def root():
    """
    ROOT ENDPOINT:
    
    PURPOSE:
    - Basic service health check
    - API documentation links
    - Service metadata
    
    PRODUCTION ENHANCEMENTS:
    - Add version-specific endpoints
    - Include build information
    - Add deployment metadata
    - Include feature flags status
    """
    return {
        "service": "TrueMile Fleet Optimization System",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
        "api_v1": "/api/v1"
    }


async def metrics_persistence_task():
    """Background task to persist metrics."""
    while True:
        try:
            await metrics_collector.persist_metrics()
            await asyncio.sleep(60)  # Persist every minute
        except Exception as e:
            logger.error("Metrics persistence task failed", error=str(e))
            await asyncio.sleep(60)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
