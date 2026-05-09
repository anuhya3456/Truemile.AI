"""
Scoring algorithms for fleet optimization.
"""
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import math

from app.models import Truck, Driver, Load
from app.infrastructure.logging import get_logger

logger = get_logger()


@dataclass
class AssignmentScore:
    """Score for a potential driver-truck-load assignment."""
    
    driver_id: str
    truck_id: str
    load_id: str
    total_score: float
    rpm_score: float
    deadhead_score: float
    hos_score: float
    driver_preference_score: float
    continuity_score: float
    utilization_score: float
    breakdowns: List[str]  # Reasons for score reduction


class ScoringWeights:
    """Weights for different scoring factors."""
    
    def __init__(
        self,
        rpm_weight: float = 0.25,
        deadhead_weight: float = 0.20,
        hos_weight: float = 0.20,
        driver_preference_weight: float = 0.15,
        continuity_weight: float = 0.10,
        utilization_weight: float = 0.10,
    ):
        self.rpm_weight = rpm_weight
        self.deadhead_weight = deadhead_weight
        self.hos_weight = hos_weight
        self.driver_preference_weight = driver_preference_weight
        self.continuity_weight = continuity_weight
        self.utilization_weight = utilization_weight
        
        # Validate weights sum to 1.0
        total = (
            rpm_weight + deadhead_weight + hos_weight + 
            driver_preference_weight + continuity_weight + utilization_weight
        )
        if abs(total - 1.0) > 0.01:
            logger.warning("Scoring weights do not sum to 1.0", total=total)


class AssignmentScorer:
    """Scores potential driver-truck-load assignments."""
    
    def __init__(self, weights: ScoringWeights = None):
        self.weights = weights or ScoringWeights()
        self.logger = logger.bind(component="assignment_scorer")
    
    def score_assignment(
        self,
        driver: Driver,
        truck: Truck,
        load: Load,
        current_location: Tuple[float, float] = None
    ) -> AssignmentScore:
        """Score a potential assignment."""
        
        breakdowns = []
        
        # Calculate individual scores
        rpm_score, rpm_breakdowns = self._score_rpm(driver, truck, load)
        breakdowns.extend(rpm_breakdowns)
        
        deadhead_score, deadhead_breakdowns = self._score_deadhead(
            truck, load, current_location
        )
        breakdowns.extend(deadhead_breakdowns)
        
        hos_score, hos_breakdowns = self._score_hos_compliance(driver, load)
        breakdowns.extend(hos_breakdowns)
        
        preference_score, preference_breakdowns = self._score_driver_preferences(
            driver, load
        )
        breakdowns.extend(preference_breakdowns)
        
        continuity_score, continuity_breakdowns = self._score_continuity(
            driver, truck, load
        )
        breakdowns.extend(continuity_breakdowns)
        
        utilization_score, utilization_breakdowns = self._score_utilization(
            driver, truck, load
        )
        breakdowns.extend(utilization_breakdowns)
        
        # Calculate weighted total score
        total_score = (
            rpm_score * self.weights.rpm_weight +
            deadhead_score * self.weights.deadhead_weight +
            hos_score * self.weights.hos_weight +
            preference_score * self.weights.driver_preference_weight +
            continuity_score * self.weights.continuity_weight +
            utilization_score * self.weights.utilization_weight
        )
        
        return AssignmentScore(
            driver_id=str(driver.id),
            truck_id=str(truck.id),
            load_id=str(load.id),
            total_score=total_score,
            rpm_score=rpm_score,
            deadhead_score=deadhead_score,
            hos_score=hos_score,
            driver_preference_score=preference_score,
            continuity_score=continuity_score,
            utilization_score=utilization_score,
            breakdowns=breakdowns,
        )
    
    def _score_rpm(self, driver: Driver, truck: Truck, load: Load) -> Tuple[float, List[str]]:
        """Score based on revenue per mile potential."""
        breakdowns = []
        
        if not load.revenue or not load.estimated_miles:
            return 0.5, ["Missing revenue or mileage data"]
        
        # Calculate base RPM
        rpm = float(load.revenue) / load.estimated_miles
        
        # Score based on RPM ranges
        if rpm >= 3.00:
            score = 1.0  # Excellent RPM
        elif rpm >= 2.50:
            score = 0.8  # Good RPM
        elif rpm >= 2.00:
            score = 0.6  # Average RPM
        elif rpm >= 1.50:
            score = 0.4  # Below average RPM
        else:
            score = 0.2  # Poor RPM
            breakdowns.append("Very low RPM")
        
        # Adjust for driver performance
        if driver.on_time_percentage < 90:
            score *= 0.9
            breakdowns.append("Low on-time percentage")
        
        if driver.safety_score < 80:
            score *= 0.8
            breakdowns.append("Low safety score")
        
        return score, breakdowns
    
    def _score_deadhead(
        self, 
        truck: Truck, 
        load: Load, 
        current_location: Tuple[float, float] = None
    ) -> Tuple[float, List[str]]:
        """Score based on deadhead miles."""
        breakdowns = []
        
        if not current_location or not truck.current_latitude or not truck.current_longitude:
            # Use truck's current location if no specific location provided
            if truck.current_latitude and truck.current_longitude:
                current_location = (truck.current_latitude, truck.current_longitude)
            else:
                return 0.5, ["Unknown truck location"]
        
        # Calculate distance from current location to pickup
        pickup_distance = self._calculate_distance(
            current_location[0], current_location[1],
            load.origin_latitude, load.origin_longitude
        )
        
        # Score based on deadhead distance
        if pickup_distance <= 50:
            score = 1.0  # Excellent - very close
        elif pickup_distance <= 100:
            score = 0.8  # Good - short deadhead
        elif pickup_distance <= 200:
            score = 0.6  # Acceptable - moderate deadhead
        elif pickup_distance <= 300:
            score = 0.4  # Poor - long deadhead
        else:
            score = 0.2  # Very poor - excessive deadhead
            breakdowns.append("Excessive deadhead distance")
        
        return score, breakdowns
    
    def _score_hos_compliance(self, driver: Driver, load: Load) -> Tuple[float, List[str]]:
        """Score based on Hours of Service compliance."""
        breakdowns = []
        
        # Check if driver has enough hours
        estimated_driving_time = (load.estimated_miles or 0) / 60.0  # Assume 60 mph average
        
        remaining_driving_hours = 11.0 - driver.driving_hours_today
        remaining_on_duty_hours = 14.0 - driver.on_duty_hours_today
        
        # Score based on HOS availability
        if estimated_driving_time <= remaining_driving_hours:
            score = 1.0  # Fully compliant
        elif estimated_driving_time <= remaining_on_duty_hours:
            score = 0.7  # May need breaks but compliant
            breakdowns.append("Will require breaks during trip")
        else:
            score = 0.3  # HOS violation risk
            breakdowns.append("HOS violation risk - insufficient hours")
        
        # Check weekly hours
        if driver.driving_hours_week + estimated_driving_time > 60.0:
            score *= 0.8
            breakdowns.append("Approaching weekly HOS limit")
        
        # Check if driver is available
        if driver.next_available_time and driver.next_available_time > datetime.utcnow():
            score = 0.1
            breakdowns.append("Driver not available")
        
        return score, breakdowns
    
    def _score_driver_preferences(self, driver: Driver, load: Load) -> Tuple[float, List[str]]:
        """Score based on driver preferences and history."""
        breakdowns = []
        score = 0.5  # Base score
        
        # Home terminal preference
        if driver.home_terminal_preference:
            # In a real system, this would check if load returns to home terminal
            # For now, give a small bonus
            score += 0.1
        
        # Route preferences
        if driver.preferred_routes:
            preferred_routes = driver.preferred_routes
            if isinstance(preferred_routes, list):
                # Check if load matches preferred routes
                # This is simplified - in reality would be more sophisticated
                if any(route in str(load.destination_city).lower() for route in preferred_routes):
                    score += 0.2
        
        # Performance-based scoring
        if driver.on_time_percentage >= 95:
            score += 0.2
        elif driver.on_time_percentage >= 90:
            score += 0.1
        
        if driver.safety_score >= 95:
            score += 0.1
        
        # Cap the score
        score = min(score, 1.0)
        
        return score, breakdowns
    
    def _score_continuity(
        self, 
        driver: Driver, 
        truck: Truck, 
        load: Load
    ) -> Tuple[float, List[str]]:
        """Score based on schedule continuity."""
        breakdowns = []
        
        # This would check if this assignment continues a logical sequence
        # For now, provide a basic implementation
        
        score = 0.5  # Base score
        
        # Check if driver has been with the same truck (continuity bonus)
        # In a real system, this would check assignment history
        score += 0.1
        
        # Check if load fits into driver's current schedule pattern
        # This is simplified - would need more sophisticated scheduling analysis
        if driver.driving_hours_today < 4.0:
            score += 0.2  # Driver has plenty of hours left today
        
        return score, breakdowns
    
    def _score_utilization(
        self, 
        driver: Driver, 
        truck: Truck, 
        load: Load
    ) -> Tuple[float, List[str]]:
        """Score based on asset utilization."""
        breakdowns = []
        
        score = 0.5  # Base score
        
        # Truck capacity utilization
        if truck.capacity_weight and load.weight:
            utilization = load.weight / truck.capacity_weight
            
            if 0.8 <= utilization <= 1.0:
                score += 0.3  # Good utilization
            elif 0.6 <= utilization < 0.8:
                score += 0.2  # Acceptable utilization
            elif utilization < 0.6:
                breakdowns.append("Low truck utilization")
                score -= 0.1
        
        # Driver utilization
        if driver.driving_hours_today < 2.0:
            score += 0.2  # Driver underutilized - good to assign
        elif driver.driving_hours_today > 8.0:
            score -= 0.1  # Driver heavily utilized
            breakdowns.append("Driver heavily utilized today")
        
        # Cap the score
        score = max(0.0, min(score, 1.0))
        
        return score, breakdowns
    
    def _calculate_distance(
        self, 
        lat1: float, 
        lon1: float, 
        lat2: float, 
        lon2: float
    ) -> float:
        """Calculate distance between two points using Haversine formula."""
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (
            math.sin(dlat / 2) ** 2 +
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        )
        
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in miles
        r = 3956
        
        return c * r


class RouteOptimizer:
    """Optimizes multi-stop routes."""
    
    def __init__(self):
        self.logger = logger.bind(component="route_optimizer")
    
    def optimize_route(
        self, 
        stops: List[Dict[str, Any]], 
        start_location: Tuple[float, float]
    ) -> List[Dict[str, Any]]:
        """Optimize route for multiple stops using nearest neighbor algorithm."""
        
        if not stops:
            return []
        
        if len(stops) == 1:
            return stops
        
        # Simple nearest neighbor algorithm
        # In production, would use more sophisticated algorithms
        optimized_route = []
        remaining_stops = stops.copy()
        current_location = start_location
        
        while remaining_stops:
            # Find nearest stop
            nearest_stop = None
            nearest_distance = float('inf')
            
            for stop in remaining_stops:
                distance = self._calculate_distance(
                    current_location[0], current_location[1],
                    stop['latitude'], stop['longitude']
                )
                
                if distance < nearest_distance:
                    nearest_distance = distance
                    nearest_stop = stop
            
            if nearest_stop:
                optimized_route.append(nearest_stop)
                remaining_stops.remove(nearest_stop)
                current_location = (nearest_stop['latitude'], nearest_stop['longitude'])
        
        return optimized_route
    
    def _calculate_distance(
        self, 
        lat1: float, 
        lon1: float, 
        lat2: float, 
        lon2: float
    ) -> float:
        """Calculate distance between two points."""
        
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
