"""
Event streaming system for the TrueMile Fleet Optimization System.
"""

from .event_bus import (
    EventBus,
    EventMessage,
    EventHandler,
    EventPriority,
    get_event_bus,
    publish_event,
)
from .handlers import (
    TruckBreakdownHandler,
    DriverUnavailableHandler,
    LoadCreatedHandler,
    DelayDetectedHandler,
    OptimizationRequestedHandler,
)

__all__ = [
    "EventBus",
    "EventMessage", 
    "EventHandler",
    "EventPriority",
    "get_event_bus",
    "publish_event",
    "TruckBreakdownHandler",
    "DriverUnavailableHandler",
    "LoadCreatedHandler",
    "DelayDetectedHandler",
    "OptimizationRequestedHandler",
]
