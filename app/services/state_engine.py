"""
Operational State Engine - Centralized state management for fleet operations.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import json

from app.infrastructure.redis import get_redis_client
from app.infrastructure.logging import get_logger

logger = get_logger()


class DriverStatus(Enum):
    """Driver status enumeration."""
    AVAILABLE = "available"
    DRIVING = "driving"
    ON_DUTY = "on_duty"
    OFF_DUTY = "off_duty"
    SICK = "sick"
    VACATION = "vacation"
    SUSPENDED = "suspended"


class TruckStatus(Enum):
    """Truck status enumeration."""
    AVAILABLE = "available"
    IN_TRANSIT = "in_transit"
    LOADING = "loading"
    UNLOADING = "unloading"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"


class AssignmentStatus(Enum):
    """Assignment status enumeration."""
    CREATED = "created"
    APPROVED = "approved"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class DriverState:
    """Driver operational state."""
    driver_id: str
    status: DriverStatus
    current_location: Optional[Dict[str, Any]] = None
    current_assignment_id: Optional[str] = None
    hos_available_minutes: float = 660.0  # 11 hours in minutes
    hos_on_duty_minutes: float = 0.0
    hos_driving_minutes: float = 0.0
    last_hos_reset: datetime = field(default_factory=datetime.utcnow)
    home_terminal_id: Optional[str] = None
    next_available_time: Optional[datetime] = None
    preferences: Dict[str, Any] = field(default_factory=dict)
    
    def is_available_for_assignment(self) -> bool:
        """Check if driver is available for assignment."""
        if self.status not in [DriverStatus.AVAILABLE, DriverStatus.OFF_DUTY]:
            return False
        
        if self.hos_available_minutes < 60:  # Less than 1 hour available
            return False
        
        if self.current_assignment_id:
            return False
        
        return True
    
    def update_hos(self, driving_minutes: float, on_duty_minutes: float):
        """Update HOS status."""
        self.hos_driving_minutes += driving_minutes
        self.hos_on_duty_minutes += on_duty_minutes
        self.hos_available_minutes = max(0, 660.0 - self.hos_driving_minutes)


@dataclass
class TruckState:
    """Truck operational state."""
    truck_id: str
    status: TruckStatus
    current_location: Optional[Dict[str, Any]] = None
    current_assignment_id: Optional[str] = None
    fuel_level_percent: float = 75.0
    engine_hours: float = 0.0
    last_maintenance_date: Optional[datetime] = None
    next_maintenance_date: Optional[datetime] = None
    home_terminal_id: Optional[str] = None
    capabilities: Dict[str, Any] = field(default_factory=dict)
    
    def is_available_for_assignment(self) -> bool:
        """Check if truck is available for assignment."""
        if self.status != TruckStatus.AVAILABLE:
            return False
        
        if self.current_assignment_id:
            return False
        
        if self.fuel_level_percent < 20.0:  # Low fuel
            return False
        
        if self.next_maintenance_date and self.next_maintenance_date <= datetime.utcnow():
            return False
        
        return True
    
    def update_location(self, location: Dict[str, Any]):
        """Update truck location."""
        self.current_location = location


@dataclass
class AssignmentState:
    """Assignment operational state."""
    assignment_id: str
    load_id: str
    driver_id: str
    truck_id: str
    status: AssignmentStatus
    estimated_pickup_time: datetime
    estimated_delivery_time: datetime
    actual_pickup_time: Optional[datetime] = None
    actual_delivery_time: Optional[datetime] = None
    current_location: Optional[Dict[str, Any]] = None
    route_progress: float = 0.0  # 0.0 to 1.0
    exceptions: List[Dict[str, Any]] = field(default_factory=list)
    
    def is_active(self) -> bool:
        """Check if assignment is currently active."""
        return self.status in [AssignmentStatus.APPROVED, AssignmentStatus.ACTIVE]
    
    def add_exception(self, exception_type: str, details: Dict[str, Any]):
        """Add an exception to the assignment."""
        exception = {
            "type": exception_type,
            "details": details,
            "timestamp": datetime.utcnow().isoformat(),
            "resolved": False
        }
        self.exceptions.append(exception)


class OperationalStateEngine:
    """Centralized operational state management engine."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
        self.redis_client = get_redis_client()
        
        # In-memory state cache
        self._driver_states: Dict[str, DriverState] = {}
        self._truck_states: Dict[str, TruckState] = {}
        self._assignment_states: Dict[str, AssignmentState] = {}
        
        # State change listeners
        self._state_listeners: Dict[str, List[callable]] = {
            "driver": [],
            "truck": [],
            "assignment": []
        }
    
    async def initialize(self):
        """Initialize the state engine."""
        try:
            # Load existing state from Redis
            await self._load_state_from_redis()
            
            # Start state persistence task
            asyncio.create_task(self._state_persistence_task())
            
            self.logger.info("Operational state engine initialized")
            
        except Exception as e:
            self.logger.error("Failed to initialize state engine", error=str(e))
            raise
    
    async def get_driver_state(self, driver_id: str) -> Optional[DriverState]:
        """Get driver operational state."""
        # Check in-memory cache first
        if driver_id in self._driver_states:
            return self._driver_states[driver_id]
        
        # Load from Redis
        try:
            state_key = f"state:{self.tenant_id}:driver:{driver_id}"
            state_data = await self.redis_client.get(state_key)
            
            if state_data:
                state_dict = json.loads(state_data)
                driver_state = DriverState(**state_dict)
                self._driver_states[driver_id] = driver_state
                return driver_state
            
        except Exception as e:
            self.logger.error("Failed to get driver state", driver_id=driver_id, error=str(e))
        
        return None
    
    async def update_driver_state(self, driver_id: str, state: DriverState):
        """Update driver operational state."""
        try:
            # Update in-memory cache
            self._driver_states[driver_id] = state
            
            # Persist to Redis
            state_key = f"state:{self.tenant_id}:driver:{driver_id}"
            state_data = json.dumps(state.__dict__, default=str)
            await self.redis_client.setex(state_key, 3600, state_data)  # 1 hour TTL
            
            # Notify listeners
            await self._notify_state_listeners("driver", driver_id, state)
            
            self.logger.debug("Driver state updated", driver_id=driver_id, status=state.status.value)
            
        except Exception as e:
            self.logger.error("Failed to update driver state", driver_id=driver_id, error=str(e))
            raise
    
    async def get_truck_state(self, truck_id: str) -> Optional[TruckState]:
        """Get truck operational state."""
        # Check in-memory cache first
        if truck_id in self._truck_states:
            return self._truck_states[truck_id]
        
        # Load from Redis
        try:
            state_key = f"state:{self.tenant_id}:truck:{truck_id}"
            state_data = await self.redis_client.get(state_key)
            
            if state_data:
                state_dict = json.loads(state_data)
                truck_state = TruckState(**state_dict)
                self._truck_states[truck_id] = truck_state
                return truck_state
            
        except Exception as e:
            self.logger.error("Failed to get truck state", truck_id=truck_id, error=str(e))
        
        return None
    
    async def update_truck_state(self, truck_id: str, state: TruckState):
        """Update truck operational state."""
        try:
            # Update in-memory cache
            self._truck_states[truck_id] = state
            
            # Persist to Redis
            state_key = f"state:{self.tenant_id}:truck:{truck_id}"
            state_data = json.dumps(state.__dict__, default=str)
            await self.redis_client.setex(state_key, 3600, state_data)  # 1 hour TTL
            
            # Notify listeners
            await self._notify_state_listeners("truck", truck_id, state)
            
            self.logger.debug("Truck state updated", truck_id=truck_id, status=state.status.value)
            
        except Exception as e:
            self.logger.error("Failed to update truck state", truck_id=truck_id, error=str(e))
            raise
    
    async def get_assignment_state(self, assignment_id: str) -> Optional[AssignmentState]:
        """Get assignment operational state."""
        # Check in-memory cache first
        if assignment_id in self._assignment_states:
            return self._assignment_states[assignment_id]
        
        # Load from Redis
        try:
            state_key = f"state:{self.tenant_id}:assignment:{assignment_id}"
            state_data = await self.redis_client.get(state_key)
            
            if state_data:
                state_dict = json.loads(state_data)
                # Convert datetime strings back to datetime objects
                if 'estimated_pickup_time' in state_dict:
                    state_dict['estimated_pickup_time'] = datetime.fromisoformat(state_dict['estimated_pickup_time'])
                if 'estimated_delivery_time' in state_dict:
                    state_dict['estimated_delivery_time'] = datetime.fromisoformat(state_dict['estimated_delivery_time'])
                if 'actual_pickup_time' in state_dict and state_dict['actual_pickup_time']:
                    state_dict['actual_pickup_time'] = datetime.fromisoformat(state_dict['actual_pickup_time'])
                if 'actual_delivery_time' in state_dict and state_dict['actual_delivery_time']:
                    state_dict['actual_delivery_time'] = datetime.fromisoformat(state_dict['actual_delivery_time'])
                
                assignment_state = AssignmentState(**state_dict)
                self._assignment_states[assignment_id] = assignment_state
                return assignment_state
            
        except Exception as e:
            self.logger.error("Failed to get assignment state", assignment_id=assignment_id, error=str(e))
        
        return None
    
    async def update_assignment_state(self, assignment_id: str, state: AssignmentState):
        """Update assignment operational state."""
        try:
            # Update in-memory cache
            self._assignment_states[assignment_id] = state
            
            # Persist to Redis
            state_key = f"state:{self.tenant_id}:assignment:{assignment_id}"
            state_data = json.dumps(state.__dict__, default=str)
            await self.redis_client.setex(state_key, 3600, state_data)  # 1 hour TTL
            
            # Notify listeners
            await self._notify_state_listeners("assignment", assignment_id, state)
            
            self.logger.debug("Assignment state updated", assignment_id=assignment_id, status=state.status.value)
            
        except Exception as e:
            self.logger.error("Failed to update assignment state", assignment_id=assignment_id, error=str(e))
            raise
    
    async def get_available_drivers(self, fleet_id: Optional[str] = None) -> List[DriverState]:
        """Get list of available drivers."""
        available_drivers = []
        
        for driver_id, driver_state in self._driver_states.items():
            if driver_state.is_available_for_assignment():
                if fleet_id is None or driver_state.home_terminal_id == fleet_id:
                    available_drivers.append(driver_state)
        
        return available_drivers
    
    async def get_available_trucks(self, fleet_id: Optional[str] = None) -> List[TruckState]:
        """Get list of available trucks."""
        available_trucks = []
        
        for truck_id, truck_state in self._truck_states.items():
            if truck_state.is_available_for_assignment():
                if fleet_id is None or truck_state.home_terminal_id == fleet_id:
                    available_trucks.append(truck_state)
        
        return available_trucks
    
    async def get_active_assignments(self, fleet_id: Optional[str] = None) -> List[AssignmentState]:
        """Get list of active assignments."""
        active_assignments = []
        
        for assignment_id, assignment_state in self._assignment_states.items():
            if assignment_state.is_active():
                active_assignments.append(assignment_state)
        
        return active_assignments
    
    async def check_assignment_consistency(self, assignment_id: str) -> Dict[str, Any]:
        """Check assignment consistency and return issues."""
        assignment = await self.get_assignment_state(assignment_id)
        if not assignment:
            return {"error": "Assignment not found"}
        
        issues = []
        
        # Check driver availability
        driver = await self.get_driver_state(assignment.driver_id)
        if driver and not driver.is_available_for_assignment():
            issues.append({
                "type": "driver_unavailable",
                "message": f"Driver {assignment.driver_id} is not available",
                "severity": "high"
            })
        
        # Check truck availability
        truck = await self.get_truck_state(assignment.truck_id)
        if truck and not truck.is_available_for_assignment():
            issues.append({
                "type": "truck_unavailable",
                "message": f"Truck {assignment.truck_id} is not available",
                "severity": "high"
            })
        
        # Check HOS compliance
        if driver and driver.hos_available_minutes < 60:
            issues.append({
                "type": "hos_violation_risk",
                "message": f"Driver HOS time is low: {driver.hos_available_minutes} minutes",
                "severity": "medium"
            })
        
        # Check schedule conflicts
        if driver and driver.current_assignment_id and driver.current_assignment_id != assignment_id:
            issues.append({
                "type": "schedule_conflict",
                "message": f"Driver already assigned to {driver.current_assignment_id}",
                "severity": "high"
            })
        
        return {
            "assignment_id": assignment_id,
            "issues": issues,
            "consistent": len(issues) == 0
        }
    
    def register_state_listener(self, entity_type: str, callback: callable):
        """Register a state change listener."""
        if entity_type in self._state_listeners:
            self._state_listeners[entity_type].append(callback)
    
    async def _notify_state_listeners(self, entity_type: str, entity_id: str, state):
        """Notify state change listeners."""
        for callback in self._state_listeners.get(entity_type, []):
            try:
                await callback(entity_id, state)
            except Exception as e:
                self.logger.error("State listener error", entity_type=entity_type, entity_id=entity_id, error=str(e))
    
    async def _load_state_from_redis(self):
        """Load existing state from Redis."""
        try:
            # Load driver states
            driver_pattern = f"state:{self.tenant_id}:driver:*"
            driver_keys = await self.redis_client.keys(driver_pattern)
            
            for key in driver_keys:
                state_data = await self.redis_client.get(key)
                if state_data:
                    state_dict = json.loads(state_data)
                    driver_id = key.split(":")[-1]
                    self._driver_states[driver_id] = DriverState(**state_dict)
            
            # Load truck states
            truck_pattern = f"state:{self.tenant_id}:truck:*"
            truck_keys = await self.redis_client.keys(truck_pattern)
            
            for key in truck_keys:
                state_data = await self.redis_client.get(key)
                if state_data:
                    state_dict = json.loads(state_data)
                    truck_id = key.split(":")[-1]
                    self._truck_states[truck_id] = TruckState(**state_dict)
            
            # Load assignment states
            assignment_pattern = f"state:{self.tenant_id}:assignment:*"
            assignment_keys = await self.redis_client.keys(assignment_pattern)
            
            for key in assignment_keys:
                state_data = await self.redis_client.get(key)
                if state_data:
                    state_dict = json.loads(state_data)
                    assignment_id = key.split(":")[-1]
                    
                    # Convert datetime strings back to datetime objects
                    if 'estimated_pickup_time' in state_dict:
                        state_dict['estimated_pickup_time'] = datetime.fromisoformat(state_dict['estimated_pickup_time'])
                    if 'estimated_delivery_time' in state_dict:
                        state_dict['estimated_delivery_time'] = datetime.fromisoformat(state_dict['estimated_delivery_time'])
                    
                    self._assignment_states[assignment_id] = AssignmentState(**state_dict)
            
            self.logger.info(
                "State loaded from Redis",
                drivers=len(self._driver_states),
                trucks=len(self._truck_states),
                assignments=len(self._assignment_states)
            )
            
        except Exception as e:
            self.logger.error("Failed to load state from Redis", error=str(e))
    
    async def _state_persistence_task(self):
        """Background task to persist state to Redis."""
        while True:
            try:
                # Persist all states to Redis
                for driver_id, state in self._driver_states.items():
                    state_key = f"state:{self.tenant_id}:driver:{driver_id}"
                    state_data = json.dumps(state.__dict__, default=str)
                    await self.redis_client.setex(state_key, 3600, state_data)
                
                for truck_id, state in self._truck_states.items():
                    state_key = f"state:{self.tenant_id}:truck:{truck_id}"
                    state_data = json.dumps(state.__dict__, default=str)
                    await self.redis_client.setex(state_key, 3600, state_data)
                
                for assignment_id, state in self._assignment_states.items():
                    state_key = f"state:{self.tenant_id}:assignment:{assignment_id}"
                    state_data = json.dumps(state.__dict__, default=str)
                    await self.redis_client.setex(state_key, 3600, state_data)
                
                await asyncio.sleep(300)  # Persist every 5 minutes
                
            except Exception as e:
                self.logger.error("State persistence task failed", error=str(e))
                await asyncio.sleep(60)  # Retry after 1 minute


# Global state engine instance (per tenant)
_state_engines: Dict[str, OperationalStateEngine] = {}


def get_state_engine(tenant_id: str) -> OperationalStateEngine:
    """Get or create state engine for tenant."""
    if tenant_id not in _state_engines:
        _state_engines[tenant_id] = OperationalStateEngine(tenant_id)
    
    return _state_engines[tenant_id]
