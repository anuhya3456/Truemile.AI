"""
Repository layer for the TrueMile Fleet Optimization System.
"""

from .base import BaseRepository, TenantScopedRepository
from .fleet import (
    FleetRepository,
    TerminalRepository,
    TruckRepository,
    DriverRepository,
    MaintenanceRepository,
    LoadRepository,
    AssignmentRepository,
)

__all__ = [
    "BaseRepository",
    "TenantScopedRepository",
    "FleetRepository",
    "TerminalRepository",
    "TruckRepository",
    "DriverRepository",
    "MaintenanceRepository",
    "LoadRepository",
    "AssignmentRepository",
]
