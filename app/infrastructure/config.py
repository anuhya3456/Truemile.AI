"""
Application configuration and settings management.
"""
import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "TrueMile Fleet Optimization"
    app_version: str = "0.1.0"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    secret_key: str = Field(default="dev-secret-key-change-in-production", env="SECRET_KEY")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Database
    database_url: str = Field(default="sqlite+aiosqlite:///./fleet_optimization.db", env="DATABASE_URL")
    database_pool_size: int = Field(default=20, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=30, env="DATABASE_MAX_OVERFLOW")
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    redis_pool_size: int = Field(default=10, env="REDIS_POOL_SIZE")
    
    # Kafka
    kafka_bootstrap_servers: Optional[str] = Field(default=None, env="KAFKA_BOOTSTRAP_SERVERS")
    kafka_topic_prefix: str = Field(default="truemile", env="KAFKA_TOPIC_PREFIX")
    
    # API
    api_v1_prefix: str = Field(default="/api/v1", env="API_V1_PREFIX")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )
    
    # Optimization
    optimization_max_iterations: int = Field(default=1000, env="OPTIMIZATION_MAX_ITERATIONS")
    optimization_time_limit_seconds: int = Field(default=30, env="OPTIMIZATION_TIME_LIMIT_SECONDS")
    optimization_solver: str = Field(default="SCIP", env="OPTIMIZATION_SOLVER")
    
    # Background Workers
    celery_broker_url: str = Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND")
    worker_concurrency: int = Field(default=4, env="WORKER_CONCURRENCY")
    
    # External Integrations
    samsara_api_base_url: str = Field(
        default="https://api.samsara.com", 
        env="SAMSARA_API_BASE_URL"
    )
    makalu_api_base_url: str = Field(
        default="https://api.makalu.com", 
        env="MAKALU_API_BASE_URL"
    )
    samsara_api_key: Optional[str] = Field(default=None, env="SAMSARA_API_KEY")
    makalu_api_key: Optional[str] = Field(default=None, env="MAKALU_API_KEY")
    
    # Observability
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    jaeger_endpoint: Optional[str] = Field(default=None, env="JAEGER_ENDPOINT")
    
    # Multi-tenancy
    default_tenant_id: str = Field(default="demo-fleet-001", env="DEFAULT_TENANT_ID")
    tenant_isolation_enabled: bool = Field(default=True, env="TENANT_ISOLATION_ENABLED")
    
    # Simulation
    simulation_mode: bool = Field(default=False, env="SIMULATION_MODE")
    simulation_speed_multiplier: float = Field(default=1.0, env="SIMULATION_SPEED_MULTIPLIER")
    simulation_event_frequency_seconds: int = Field(default=30, env="SIMULATION_EVENT_FREQUENCY_SECONDS")
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "allow"
    }


# Global settings instance
settings = Settings()
