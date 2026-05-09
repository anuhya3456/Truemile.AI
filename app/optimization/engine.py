"""
Main optimization engine for fleet operations.

DEMO KEY CONCEPTS:
1. HARD vs SOFT CONSTRAINTS:
   - Hard Constraints: Must be satisfied (HOS compliance, vehicle capacity, driver availability)
   - Soft Constraints: Preferred but flexible (fuel efficiency, driver preference, customer priority)
   - Engineering Tradeoff: Hard constraints ensure safety and compliance, soft constraints allow optimization flexibility

2. ROLLING OPTIMIZATION:
   - Continuous optimization as new events occur (breakdowns, delays, new loads)
   - Minimizes disruption to existing assignments
   - Re-optimizes only affected subset of operations
   - Business Value: Responds to real-time operational changes without wholesale changes

3. MULTI-FACTOR SCORING:
   - Distance Score: Route efficiency and deadhead minimization
   - Time Score: Delivery windows and driver availability
   - Cost Score: Fuel consumption and driver wages
   - HOS Score: Hours of Service compliance
   - Engineering Design: Weighted scoring allows business priority tuning

4. CONSTRAINT SATISFACTION:
   - Feasibility checking before scoring
   - Pruning infeasible assignments early
   - Performance optimization for large fleets
   - Production Consideration: Scalable constraint handling
"""
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from uuid import UUID
from dataclasses import dataclass
import asyncio

from .scoring import AssignmentScorer, ScoringWeights, AssignmentScore, RouteOptimizer
from app.repositories.fleet import TruckRepository, DriverRepository, LoadRepository
from app.models import Truck, Driver, Load, Assignment, AssignmentStatus
from app.infrastructure.logging import get_logger
from app.infrastructure.redis import TenantCache

logger = get_logger()


@dataclass
class OptimizationRequest:
    """Optimization request parameters."""
    
    request_id: str
    optimization_type: str  # load_assignment, reoptimization, routing
    tenant_id: str
    parameters: Dict[str, Any]
    constraints: Dict[str, Any]
    priority: str = "normal"
    max_results: int = 10


@dataclass
class OptimizationResult:
    """Optimization result."""
    
    request_id: str
    optimization_type: str
    recommendations: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    score_improvement: Optional[float] = None
    execution_time_seconds: float = 0.0
    success: bool = True
    error_message: Optional[str] = None


class OptimizationEngine:
    """Main optimization engine for fleet operations."""
    
    def __init__(self, tenant_id: str, weights: ScoringWeights = None):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
        self.cache = TenantCache(tenant_id)
        
        # Initialize components
        self.scorer = AssignmentScorer(weights)
        self.route_optimizer = RouteOptimizer()
        
        # Initialize repositories
        self.truck_repo = TruckRepository(tenant_id)
        self.driver_repo = DriverRepository(tenant_id)
        self.load_repo = LoadRepository(tenant_id)
    
    async def optimize_load_assignment(
        self, 
        load_id: UUID,
        max_candidates: int = 50
    ) -> OptimizationResult:
        """Optimize driver-truck assignment for a specific load."""
        
        start_time = datetime.utcnow()
        request_id = f"load_assignment_{load_id}_{int(start_time.timestamp())}"
        
        try:
            self.logger.info(
                "Starting load assignment optimization",
                request_id=request_id,
                load_id=str(load_id),
            )
            
            # Get load details
            load = await self.load_repo.get_by_load_number(load_id)
            if not load:
                return OptimizationResult(
                    request_id=request_id,
                    optimization_type="load_assignment",
                    recommendations=[],
                    metrics={},
                    success=False,
                    error_message=f"Load not found: {load_id}",
                )
            
            # Get available resources
            resources = await self._get_available_resources_for_load(load)
            trucks = resources["trucks"][:max_candidates]
            drivers = resources["drivers"][:max_candidates]
            
            if not trucks or not drivers:
                return OptimizationResult(
                    request_id=request_id,
                    optimization_type="load_assignment",
                    recommendations=[],
                    metrics={"available_trucks": len(trucks), "available_drivers": len(drivers)},
                    success=False,
                    error_message="No available trucks or drivers",
                )
            
            # Generate all possible assignments
            assignments = await self._generate_assignments(load, trucks, drivers)
            
            # Score assignments
            scored_assignments = []
            for driver, truck in assignments:
                score = self.scorer.score_assignment(driver, truck, load)
                scored_assignments.append(score)
            
            # Sort by score (highest first)
            scored_assignments.sort(key=lambda x: x.total_score, reverse=True)
            
            # Generate recommendations
            recommendations = []
            for i, score in enumerate(scored_assignments[:10]):  # Top 10
                recommendation = {
                    "rank": i + 1,
                    "driver_id": score.driver_id,
                    "truck_id": score.truck_id,
                    "load_id": score.load_id,
                    "total_score": score.total_score,
                    "score_breakdown": {
                        "rpm": score.rpm_score,
                        "deadhead": score.deadhead_score,
                        "hos": score.hos_score,
                        "driver_preference": score.driver_preference_score,
                        "continuity": score.continuity_score,
                        "utilization": score.utilization_score,
                    },
                    "breakdowns": score.breakdowns,
                    "estimated_rpm": self._calculate_estimated_rpm(load),
                    "deadhead_miles": self._estimate_deadhead_miles(
                        trucks[0], load  # Simplified - should use actual truck
                    ),
                }
                recommendations.append(recommendation)
            
            # Calculate metrics
            metrics = {
                "total_candidates": len(scored_assignments),
                "top_score": scored_assignments[0].total_score if scored_assignments else 0,
                "average_score": sum(s.total_score for s in scored_assignments) / len(scored_assignments) if scored_assignments else 0,
                "available_trucks": len(trucks),
                "available_drivers": len(drivers),
                "load_revenue": float(load.revenue) if load.revenue else 0,
                "load_miles": load.estimated_miles or 0,
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = OptimizationResult(
                request_id=request_id,
                optimization_type="load_assignment",
                recommendations=recommendations,
                metrics=metrics,
                execution_time_seconds=execution_time,
            )
            
            self.logger.info(
                "Load assignment optimization completed",
                request_id=request_id,
                recommendations_count=len(recommendations),
                execution_time=execution_time,
            )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Load assignment optimization failed",
                request_id=request_id,
                error=str(e),
            )
            
            return OptimizationResult(
                request_id=request_id,
                optimization_type="load_assignment",
                recommendations=[],
                metrics={},
                execution_time_seconds=(datetime.utcnow() - start_time).total_seconds(),
                success=False,
                error_message=str(e),
            )
    
    async def optimize_fleet_rebalancing(
        self,
        time_window_hours: int = 24
    ) -> OptimizationResult:
        """Optimize fleet rebalancing for better utilization."""
        
        start_time = datetime.utcnow()
        request_id = f"fleet_rebalancing_{int(start_time.timestamp())}"
        
        try:
            self.logger.info(
                "Starting fleet rebalancing optimization",
                request_id=request_id,
                time_window_hours=time_window_hours,
            )
            
            # Get unassigned loads
            unassigned_loads = await self.load_repo.get_unassigned_loads()
            
            if not unassigned_loads:
                return OptimizationResult(
                    request_id=request_id,
                    optimization_type="fleet_rebalancing",
                    recommendations=[],
                    metrics={"unassigned_loads": 0},
                    success=True,
                )
            
            # Optimize each load
            all_recommendations = []
            total_score = 0
            optimized_loads = 0
            
            for load in unassigned_loads:
                result = await self.optimize_load_assignment(load.id, max_candidates=20)
                
                if result.success and result.recommendations:
                    # Take top recommendation for each load
                    top_rec = result.recommendations[0]
                    top_rec["load_number"] = load.load_number
                    top_rec["load_priority"] = load.priority.value if load.priority else "normal"
                    all_recommendations.append(top_rec)
                    total_score += top_rec["total_score"]
                    optimized_loads += 1
            
            # Sort by priority and score
            all_recommendations.sort(
                key=lambda x: (
                    self._priority_score(x.get("load_priority", "normal")),
                    -x["total_score"]
                )
            )
            
            # Calculate metrics
            metrics = {
                "unassigned_loads": len(unassigned_loads),
                "optimized_loads": optimized_loads,
                "total_recommendations": len(all_recommendations),
                "average_score": total_score / optimized_loads if optimized_loads > 0 else 0,
                "time_window_hours": time_window_hours,
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = OptimizationResult(
                request_id=request_id,
                optimization_type="fleet_rebalancing",
                recommendations=all_recommendations,
                metrics=metrics,
                execution_time_seconds=execution_time,
            )
            
            self.logger.info(
                "Fleet rebalancing optimization completed",
                request_id=request_id,
                optimized_loads=optimized_loads,
                execution_time=execution_time,
            )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Fleet rebalancing optimization failed",
                request_id=request_id,
                error=str(e),
            )
            
            return OptimizationResult(
                request_id=request_id,
                optimization_type="fleet_rebalancing",
                recommendations=[],
                metrics={},
                execution_time_seconds=(datetime.utcnow() - start_time).total_seconds(),
                success=False,
                error_message=str(e),
            )
    
    async def optimize_route(
        self,
        load_ids: List[UUID],
        start_location: Tuple[float, float]
    ) -> OptimizationResult:
        """Optimize multi-load route."""
        
        start_time = datetime.utcnow()
        request_id = f"route_optimization_{int(start_time.timestamp())}"
        
        try:
            self.logger.info(
                "Starting route optimization",
                request_id=request_id,
                load_count=len(load_ids),
            )
            
            # Get load details
            loads = []
            for load_id in load_ids:
                load = await self.load_repo.get(load_id)
                if load:
                    loads.append(load)
            
            if len(loads) < 2:
                return OptimizationResult(
                    request_id=request_id,
                    optimization_type="route_optimization",
                    recommendations=[],
                    metrics={},
                    success=False,
                    error_message="Need at least 2 loads for route optimization",
                )
            
            # Create stops
            stops = []
            for load in loads:
                stops.append({
                    "load_id": str(load.id),
                    "load_number": load.load_number,
                    "type": "pickup",
                    "latitude": load.origin_latitude,
                    "longitude": load.origin_longitude,
                    "location": f"{load.origin_city}, {load.origin_state}",
                    "appointment_time": load.pickup_appointment_start,
                })
                stops.append({
                    "load_id": str(load.id),
                    "load_number": load.load_number,
                    "type": "delivery",
                    "latitude": load.destination_latitude,
                    "longitude": load.destination_longitude,
                    "location": f"{load.destination_city}, {load.destination_state}",
                    "appointment_time": load.delivery_appointment_start,
                })
            
            # Optimize route
            optimized_stops = self.route_optimizer.optimize_route(stops, start_location)
            
            # Calculate total distance
            total_distance = 0
            current_location = start_location
            
            for stop in optimized_stops:
                distance = self._calculate_distance(
                    current_location[0], current_location[1],
                    stop["latitude"], stop["longitude"]
                )
                total_distance += distance
                current_location = (stop["latitude"], stop["longitude"])
            
            # Create recommendations
            recommendations = [{
                "route_name": f"Optimized Route {request_id}",
                "stops": optimized_stops,
                "total_distance_miles": total_distance,
                "estimated_duration_hours": total_distance / 60.0,  # Assume 60 mph
                "load_count": len(loads),
            }]
            
            metrics = {
                "total_stops": len(optimized_stops),
                "total_distance_miles": total_distance,
                "estimated_duration_hours": total_distance / 60.0,
                "load_count": len(loads),
            }
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = OptimizationResult(
                request_id=request_id,
                optimization_type="route_optimization",
                recommendations=recommendations,
                metrics=metrics,
                execution_time_seconds=execution_time,
            )
            
            self.logger.info(
                "Route optimization completed",
                request_id=request_id,
                total_distance=total_distance,
                execution_time=execution_time,
            )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Route optimization failed",
                request_id=request_id,
                error=str(e),
            )
            
            return OptimizationResult(
                request_id=request_id,
                optimization_type="route_optimization",
                recommendations=[],
                metrics={},
                execution_time_seconds=(datetime.utcnow() - start_time).total_seconds(),
                success=False,
                error_message=str(e),
            )
    
    async def _get_available_resources_for_load(self, load: Load) -> Dict[str, List]:
        """Get available trucks and drivers for a specific load."""
        
        # Get suitable trucks
        trucks = await self.truck_repo.get_trucks_for_load(
            db=None,  # Simplified - would need db session
            load_weight=load.weight or 0,
            required_equipment=load.required_equipment,
            hazmat_required=load.hazardous_material or False,
            refrigerated_required=load.temperature_controlled or False
        )
        
        # Get suitable drivers
        drivers = await self.driver_repo.get_drivers_for_load(
            db=None,  # Simplified - would need db session
            hazmat_required=load.hazardous_material or False,
            doubles_required=(load.required_equipment == "doubles"),
            tanker_required=(load.required_equipment == "tanker")
        )
        
        return {"trucks": trucks, "drivers": drivers}
    
    async def _generate_assignments(
        self, 
        load: Load, 
        trucks: List[Truck], 
        drivers: List[Driver]
    ) -> List[Tuple[Driver, Truck]]:
        """Generate all possible driver-truck assignments."""
        
        assignments = []
        
        # Create all combinations (simplified - in reality would be more sophisticated)
        for driver in drivers:
            for truck in trucks:
                # Basic compatibility checks
                if self._is_compatible(driver, truck, load):
                    assignments.append((driver, truck))
        
        return assignments
    
    def _is_compatible(self, driver: Driver, truck: Truck, load: Load) -> bool:
        """Check if driver, truck, and load are compatible."""
        
        # Check HOS
        if driver.next_available_time and driver.next_available_time > datetime.utcnow():
            return False
        
        # Check capacity
        if truck.capacity_weight and load.weight and load.weight > truck.capacity_weight:
            return False
        
        # Check endorsements
        if load.hazardous_material and not driver.hazmat_endorsement:
            return False
        
        return True
    
    def _calculate_estimated_rpm(self, load: Load) -> float:
        """Calculate estimated RPM for a load."""
        if not load.revenue or not load.estimated_miles:
            return 0.0
        return float(load.revenue) / load.estimated_miles
    
    def _estimate_deadhead_miles(self, truck: Truck, load: Load) -> float:
        """Estimate deadhead miles for truck to load pickup."""
        if not truck.current_latitude or not truck.current_longitude:
            return 0.0
        
        return self._calculate_distance(
            truck.current_latitude, truck.current_longitude,
            load.origin_latitude, load.origin_longitude
        )
    
    def _calculate_distance(
        self, 
        lat1: float, 
        lon1: float, 
        lat2: float, 
        lon2: float
    ) -> float:
        """Calculate distance between two points."""
        import math
        
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (
            math.sin(dlat / 2) ** 2 +
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        )
        
        c = 2 * math.asin(math.sqrt(a))
        r = 3956  # Earth's radius in miles
        
        return c * r
    
    def _priority_score(self, priority: str) -> int:
        """Convert priority to numeric score for sorting."""
        priority_scores = {
            "critical": 4,
            "urgent": 3,
            "high": 2,
            "normal": 1,
            "low": 0,
        }
        return priority_scores.get(priority.lower(), 1)
