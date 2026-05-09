"""
Structured logging configuration for the TrueMile system.
"""
import logging
import sys
from typing import Any, Dict
import structlog
from rich.console import Console
from rich.logging import RichHandler

from .config import settings


def setup_logging() -> None:
    """Configure structured logging with Rich formatting."""
    
    # Configure structlog processors
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    
    if settings.debug:
        processors.append(structlog.dev.ConsoleRenderer())
    else:
        processors.append(structlog.processors.JSONRenderer())
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(
                console=Console(stderr=True),
                show_time=True,
                show_level=True,
                show_path=settings.debug,
                markup=True,
                rich_tracebacks=True,
            )
        ],
    )
    
    # Set specific logger levels
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.debug else logging.WARNING
    )
    logging.getLogger("celery").setLevel(logging.INFO)


class TenantLogger:
    """Logger that automatically includes tenant context."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = structlog.get_logger()
    
    def bind(self, **kwargs: Any) -> structlog.BoundLogger:
        """Bind additional context to the logger."""
        return self.logger.bind(tenant_id=self.tenant_id, **kwargs)
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Log info message with tenant context."""
        self.bind(**kwargs).info(message)
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log warning message with tenant context."""
        self.bind(**kwargs).warning(message)
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Log error message with tenant context."""
        self.bind(**kwargs).error(message)
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log debug message with tenant context."""
        self.bind(**kwargs).debug(message)


def get_logger(tenant_id: str = None) -> structlog.BoundLogger:
    """Get a logger instance with optional tenant context."""
    if tenant_id:
        return TenantLogger(tenant_id).bind()
    return structlog.get_logger()


def log_event(
    event_type: str,
    tenant_id: str,
    entity_id: str,
    message: str,
    **kwargs: Any
) -> None:
    """Log structured event with consistent fields."""
    get_logger(tenant_id).info(
        message,
        event_type=event_type,
        entity_id=entity_id,
        tenant_id=tenant_id,
        **kwargs
    )
