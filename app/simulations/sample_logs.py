"""
Sample logs and optimization data for demonstration purposes.
"""
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List

# Sample optimization logs
OPTIMIZATION_LOGS = [
    {
        "timestamp": "2024-05-08T10:30:00Z",
        "level": "INFO",
        "event": "optimization_started",
        "data": {
            "optimization_id": "opt_001",
            "type": "load_assignment",
            "parameters": {
                "max_driving_hours": 11.0,
                "max_on_duty_hours": 14.0,
                "optimization_window": "24h"
            },
            "loads_count": 15,
            "available_drivers": 8,
            "available_trucks": 7
        }
    },
    {
        "timestamp": "2024-05-08T10:30:15Z",
        "level": "DEBUG",
        "event": "scoring_calculations",
        "data": {
            "load_id": "LD001234",
            "driver_id": "DRV001",
            "truck_id": "TRK001",
            "scores": {
                "distance_score": 0.85,
                "time_score": 0.92,
                "cost_score": 0.78,
                "hos_score": 0.95,
                "overall_score": 0.87
            },
            "factors": {
                "distance_miles": 245,
                "estimated_time_hours": 4.5,
                "fuel_cost": 89.50,
                "driver_hos_available": 8.5,
                "truck_fuel_level": 0.78
            }
        }
    },
    {
        "timestamp": "2024-05-08T10:30:45Z",
        "level": "INFO",
        "event": "optimization_completed",
        "data": {
            "optimization_id": "opt_001",
            "status": "success",
            "execution_time_seconds": 45.2,
            "recommendations": [
                {
                    "rank": 1,
                    "load_id": "LD001234",
                    "driver_id": "DRV001",
                    "truck_id": "TRK001",
                    "score": 0.87,
                    "confidence": 0.92,
                    "estimated_savings": 156.75,
                    "reasoning": "Best HOS compliance and fuel efficiency"
                },
                {
                    "rank": 2,
                    "load_id": "LD001235",
                    "driver_id": "DRV002",
                    "truck_id": "TRK002",
                    "score": 0.82,
                    "confidence": 0.88,
                    "estimated_savings": 134.25,
                    "reasoning": "Good time window match"
                }
            ],
            "metrics": {
                "total_score_improvement": 0.15,
                "estimated_cost_savings": 291.00,
                "utilization_improvement": 0.12
            }
        }
    },
    {
        "timestamp": "2024-05-08T10:31:00Z",
        "level": "INFO",
        "event": "workflow_triggered",
        "data": {
            "workflow_id": "wf_001",
            "type": "load_assignment_approval",
            "trigger_event": "optimization_completed",
            "steps": [
                "validate_recommendations",
                "check_driver_availability",
                "check_truck_maintenance",
                "request_human_approval",
                "create_assignment"
            ],
            "current_step": "validate_recommendations"
        }
    }
]

# Sample event replay flow
EVENT_REPLAY_FLOW = [
    {
        "event_id": "evt_001",
        "event_type": "truck_breakdown",
        "timestamp": "2024-05-08T09:15:00Z",
        "entity_type": "truck",
        "entity_id": "TRK003",
        "data": {
            "location": {
                "latitude": 41.8781,
                "longitude": -87.6298,
                "address": "I-90 near Chicago, IL"
            },
            "issue": "Engine failure",
            "severity": "high",
            "affected_loads": ["LD001236", "LD001237"],
            "driver_id": "DRV003"
        }
    },
    {
        "event_id": "evt_002",
        "event_type": "driver_unavailable",
        "timestamp": "2024-05-08T09:20:00Z",
        "entity_type": "driver",
        "entity_id": "DRV004",
        "data": {
            "reason": "sick",
            "availability_time": "2024-05-09T08:00:00Z",
            "affected_assignments": ["AS001"],
            "replacement_needed": True
        }
    },
    {
        "event_id": "evt_003",
        "event_type": "delay_detected",
        "timestamp": "2024-05-08T10:45:00Z",
        "entity_type": "assignment",
        "entity_id": "AS002",
        "data": {
            "delay_minutes": 120,
            "reason": "traffic_congestion",
            "current_location": {
                "latitude": 40.7128,
                "longitude": -74.0060,
                "address": "I-95 near New York, NY"
            },
            "impact": {
                "delivery_delay": 90,
                "customer_notification": True,
                "penalty_risk": "medium"
            }
        }
    }
]

# Sample workflow execution logs
WORKFLOW_EXECUTION_LOGS = [
    {
        "workflow_id": "wf_001",
        "workflow_type": "truck_breakdown_recovery",
        "timestamp": "2024-05-08T09:16:00Z",
        "step": "assess_situation",
        "status": "completed",
        "duration_seconds": 15.2,
        "result": {
            "severity": "high",
            "immediate_action": "dispatch_mechanic",
            "affected_loads": 2,
            "estimated_downtime": 240
        }
    },
    {
        "workflow_id": "wf_001",
        "workflow_type": "truck_breakdown_recovery",
        "timestamp": "2024-05-08T09:16:30Z",
        "step": "dispatch_mechanic",
        "status": "completed",
        "duration_seconds": 8.7,
        "result": {
            "mechanic_id": "MECH001",
            "eta_minutes": 45,
            "location": "Chicago, IL"
        }
    },
    {
        "workflow_id": "wf_001",
        "workflow_type": "truck_breakdown_recovery",
        "timestamp": "2024-05-08T09:17:00Z",
        "step": "reassign_loads",
        "status": "in_progress",
        "duration_seconds": 0,
        "result": {
            "loads_to_reassign": ["LD001236", "LD001237"],
            "available_trucks": 5,
            "available_drivers": 6
        }
    }
]

def get_sample_logs() -> Dict[str, Any]:
    """Get all sample logs for demonstration."""
    return {
        "optimization_logs": OPTIMIZATION_LOGS,
        "event_replay_flow": EVENT_REPLAY_FLOW,
        "workflow_execution_logs": WORKFLOW_EXECUTION_LOGS
    }

def format_log_for_display(log_entry: Dict[str, Any]) -> str:
    """Format log entry for display."""
    timestamp = log_entry["timestamp"]
    level = log_entry["level"]
    event = log_entry["event"]
    data = json.dumps(log_entry["data"], indent=2)
    
    return f"[{timestamp}] {level}: {event}\n{data}\n"

def generate_realistic_metrics() -> Dict[str, Any]:
    """Generate realistic operational metrics."""
    return {
        "fleet_metrics": {
            "total_trucks": 50,
            "available_trucks": 35,
            "in_transit_trucks": 12,
            "maintenance_trucks": 3,
            "utilization_rate": 0.70,
            "average_miles_per_day": 450,
            "fuel_efficiency_mpg": 6.8
        },
        "driver_metrics": {
            "total_drivers": 45,
            "available_drivers": 32,
            "driving_drivers": 10,
            "off_duty_drivers": 3,
            "hos_compliance_rate": 0.96,
            "average_hours_per_day": 8.5,
            "turnover_rate": 0.12
        },
        "load_metrics": {
            "total_loads": 156,
            "active_loads": 45,
            "completed_loads": 98,
            "cancelled_loads": 13,
            "on_time_delivery_rate": 0.925,
            "average_revenue_per_load": 2847.50,
            "deadhead_percentage": 0.123
        },
        "optimization_metrics": {
            "total_optimizations": 89,
            "successful_optimizations": 84,
            "average_execution_time": 3.2,
            "average_score_improvement": 0.15,
            "total_cost_savings": 15420.75,
            "recommendation_acceptance_rate": 0.78
        },
        "system_metrics": {
            "api_response_time_ms": 125.5,
            "event_processing_rate": 45.2,
            "workflow_success_rate": 0.87,
            "system_uptime_hours": 8760,
            "error_rate": 0.02
        }
    }

if __name__ == "__main__":
    # Display sample logs
    logs = get_sample_logs()
    
    print("=== SAMPLE OPTIMIZATION LOGS ===")
    for log in logs["optimization_logs"]:
        print(format_log_for_display(log))
    
    print("\n=== SAMPLE EVENT REPLAY FLOW ===")
    for event in logs["event_replay_flow"]:
        print(f"Event: {event['event_type']} - {event['entity_id']}")
        print(f"Data: {json.dumps(event['data'], indent=2)}\n")
    
    print("\n=== SAMPLE WORKFLOW EXECUTION LOGS ===")
    for log in logs["workflow_execution_logs"]:
        print(f"Workflow {log['workflow_id']} - {log['step']}: {log['status']}")
        print(f"Result: {json.dumps(log['result'], indent=2)}\n")
    
    print("\n=== REALISTIC METRICS ===")
    metrics = generate_realistic_metrics()
    print(json.dumps(metrics, indent=2))
