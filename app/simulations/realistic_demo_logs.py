"""
Realistic demo logs and traces for TrueMile Fleet Optimization System.
"""
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List

# Realistic optimization logs with detailed scoring
OPTIMIZATION_DEMO_LOGS = [
    {
        "timestamp": "2024-05-08T10:30:00Z",
        "level": "INFO",
        "event": "optimization_started",
        "data": {
            "optimization_id": "opt_demo_001",
            "type": "load_assignment",
            "tenant_id": "demo_fleet",
            "parameters": {
                "max_driving_hours": 11.0,
                "max_on_duty_hours": 14.0,
                "optimization_window": "24h",
                "cost_weight": 0.3,
                "time_weight": 0.4,
                "hos_weight": 0.3
            },
            "loads_count": 12,
            "available_drivers": 8,
            "available_trucks": 7,
            "constraints": {
                "hard_constraints": ["HOS compliance", "vehicle capacity", "driver availability"],
                "soft_constraints": ["fuel efficiency", "driver preference", "customer priority"]
            }
        }
    },
    {
        "timestamp": "2024-05-08T10:30:15Z",
        "level": "DEBUG",
        "event": "scoring_calculation",
        "data": {
            "load_id": "LD_DEMO_001",
            "driver_id": "DRV_DEMO_001",
            "truck_id": "TRK_DEMO_001",
            "location": {
                "pickup": {"lat": 41.8781, "lng": -87.6298, "city": "Chicago, IL"},
                "dropoff": {"lat": 41.8781, "lng": -87.6298, "city": "Indianapolis, IN"}
            },
            "scores": {
                "distance_score": 0.85,
                "time_score": 0.92,
                "cost_score": 0.78,
                "hos_score": 0.95,
                "overall_score": 0.87
            },
            "factors": {
                "distance_miles": 185,
                "estimated_time_hours": 3.5,
                "fuel_cost": 67.50,
                "driver_hos_available": 8.5,
                "truck_fuel_level": 0.78,
                "deadhead_miles": 15
            },
            "constraint_check": {
                "hos_compliant": True,
                "vehicle_capacity_ok": True,
                "driver_available": True,
                "time_window_feasible": True
            }
        }
    },
    {
        "timestamp": "2024-05-08T10:30:45Z",
        "level": "INFO",
        "event": "optimization_completed",
        "data": {
            "optimization_id": "opt_demo_001",
            "status": "success",
            "execution_time_seconds": 45.2,
            "recommendations": [
                {
                    "rank": 1,
                    "load_id": "LD_DEMO_001",
                    "driver_id": "DRV_DEMO_001",
                    "truck_id": "TRK_DEMO_001",
                    "score": 0.87,
                    "confidence": 0.92,
                    "estimated_savings": 156.75,
                    "reasoning": "Best HOS compliance and fuel efficiency",
                    "assignment_details": {
                        "pickup_time": "2024-05-08T14:00:00Z",
                        "dropoff_time": "2024-05-08T17:30:00Z",
                        "route_miles": 185,
                        "fuel_consumption": 27.2,
                        "driver_cost": 89.50,
                        "fuel_cost": 67.50
                    }
                },
                {
                    "rank": 2,
                    "load_id": "LD_DEMO_002",
                    "driver_id": "DRV_DEMO_002",
                    "truck_id": "TRK_DEMO_002",
                    "score": 0.82,
                    "confidence": 0.88,
                    "estimated_savings": 134.25,
                    "reasoning": "Good time window match, minimal deadhead",
                    "assignment_details": {
                        "pickup_time": "2024-05-08T15:30:00Z",
                        "dropoff_time": "2024-05-08T19:15:00Z",
                        "route_miles": 220,
                        "fuel_consumption": 32.4,
                        "driver_cost": 95.00,
                        "fuel_cost": 80.25
                    }
                }
            ],
            "metrics": {
                "total_score_improvement": 0.15,
                "estimated_cost_savings": 291.00,
                "utilization_improvement": 0.12,
                "deadhead_reduction": 0.08
            }
        }
    }
]

# Realistic workflow execution traces
WORKFLOW_EXECUTION_TRACES = [
    {
        "workflow_id": "wf_demo_001",
        "workflow_type": "truck_breakdown_recovery",
        "tenant_id": "demo_fleet",
        "trigger_event": {
            "event_type": "truck_breakdown",
            "entity_id": "TRK_DEMO_003",
            "timestamp": "2024-05-08T09:15:00Z",
            "data": {
                "location": {"lat": 41.8781, "lng": -87.6298, "city": "Chicago, IL"},
                "issue": "Engine failure",
                "severity": "high",
                "affected_loads": ["LD_DEMO_003", "LD_DEMO_004"],
                "driver_id": "DRV_DEMO_003"
            }
        }
    },
    {
        "workflow_id": "wf_demo_001",
        "step": "assess_situation",
        "timestamp": "2024-05-08T09:16:00Z",
        "status": "completed",
        "duration_seconds": 15.2,
        "result": {
            "severity": "high",
            "immediate_action": "dispatch_mechanic",
            "affected_loads": 2,
            "estimated_downtime": 240,
            "impact_assessment": {
                "revenue_impact": 2500.00,
                "customer_impact": "medium",
                "driver_impact": "waiting_for_reassignment"
            }
        }
    },
    {
        "workflow_id": "wf_demo_001",
        "step": "dispatch_mechanic",
        "timestamp": "2024-05-08T09:16:30Z",
        "status": "completed",
        "duration_seconds": 8.7,
        "result": {
            "mechanic_id": "MECH_DEMO_001",
            "eta_minutes": 45,
            "location": "Chicago, IL",
            "contact_info": "+1-555-0123-4567"
        }
    },
    {
        "workflow_id": "wf_demo_001",
        "step": "reassign_loads",
        "timestamp": "2024-05-08T09:17:00Z",
        "status": "in_progress",
        "duration_seconds": 0,
        "result": {
            "loads_to_reassign": ["LD_DEMO_003", "LD_DEMO_004"],
            "available_trucks": 5,
            "available_drivers": 6,
            "optimization_triggered": True,
            "optimization_id": "opt_demo_002"
        }
    },
    {
        "workflow_id": "wf_demo_001",
        "step": "notify_stakeholders",
        "timestamp": "2024-05-08T09:18:00Z",
        "status": "pending",
        "result": {
            "notifications_queued": [
                {"type": "customer", "recipient": "customer_service@demo.com", "load_ids": ["LD_DEMO_003", "LD_DEMO_004"]},
                {"type": "driver", "recipient": "DRV_DEMO_003", "message": "Truck breakdown - awaiting reassignment"},
                {"type": "dispatch", "recipient": "dispatch@demo.com", "message": "Critical: Truck TRK_DEMO_003 breakdown"}
            ]
        }
    }
]

# Rolling optimization logs
ROLLING_OPTIMIZATION_LOGS = [
    {
        "timestamp": "2024-05-08T11:00:00Z",
        "level": "INFO",
        "event": "rolling_optimization_triggered",
        "data": {
            "trigger_type": "continuous_monitoring",
            "reason": "new_load_created",
            "load_id": "LD_DEMO_005",
            "priority": "high",
            "window_size_minutes": 60,
            "affected_assignments": 3
        }
    },
    {
        "timestamp": "2024-05-08T11:00:15Z",
        "level": "DEBUG",
        "event": "rolling_optimization_analysis",
        "data": {
            "current_assignments": 8,
            "new_loads": 1,
            "changed_constraints": ["driver_hos", "truck_maintenance"],
            "optimization_scope": {
                "truck_ids": ["TRK_DEMO_001", "TRK_DEMO_002", "TRK_DEMO_004"],
                "driver_ids": ["DRV_DEMO_001", "DRV_DEMO_002", "DRV_DEMO_004"],
                "load_ids": ["LD_DEMO_001", "LD_DEMO_002", "LD_DEMO_005"]
            },
            "disruption_cost": 450.00,
            "improvement_potential": 0.08
        }
    },
    {
        "timestamp": "2024-05-08T11:01:00Z",
        "level": "INFO",
        "event": "rolling_optimization_completed",
        "data": {
            "status": "success",
            "execution_time_seconds": 45.0,
            "changes_made": 2,
            "net_improvement": 0.06,
            "disruption_minimized": True,
            "changes": [
                {
                    "type": "reassignment",
                    "load_id": "LD_DEMO_005",
                    "old_driver": "DRV_DEMO_003",
                    "new_driver": "DRV_DEMO_004",
                    "old_truck": "TRK_DEMO_003",
                    "new_truck": "TRK_DEMO_004",
                    "reason": "better HOS compliance"
                }
            ]
        }
    }
]

# Tenant isolation demonstration logs
TENANT_ISOLATION_LOGS = [
    {
        "timestamp": "2024-05-08T10:30:00Z",
        "level": "INFO",
        "event": "tenant_request",
        "data": {
            "tenant_id": "fleet_alpha",
            "request_path": "/api/v1/fleet",
            "user_id": "user_alpha_001",
            "request_id": "req_alpha_001"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:01Z",
        "level": "DEBUG",
        "event": "tenant_query_filtering",
        "data": {
            "tenant_id": "fleet_alpha",
            "table": "fleets",
            "where_clause": "WHERE tenant_id = 'fleet_alpha'",
            "query": "SELECT * FROM fleets WHERE tenant_id = 'fleet_alpha'"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:02Z",
        "level": "INFO",
        "event": "tenant_response",
        "data": {
            "tenant_id": "fleet_alpha",
            "request_id": "req_alpha_001",
            "response_time_ms": 45,
            "records_returned": 3,
            "data_isolation": "verified"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:05Z",
        "level": "INFO",
        "event": "tenant_request",
        "data": {
            "tenant_id": "fleet_beta",
            "request_path": "/api/v1/fleet",
            "user_id": "user_beta_001",
            "request_id": "req_beta_001"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:06Z",
        "level": "DEBUG",
        "event": "tenant_query_filtering",
        "data": {
            "tenant_id": "fleet_beta",
            "table": "fleets",
            "where_clause": "WHERE tenant_id = 'fleet_beta'",
            "query": "SELECT * FROM fleets WHERE tenant_id = 'fleet_beta'"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:07Z",
        "level": "INFO",
        "event": "tenant_response",
        "data": {
            "tenant_id": "fleet_beta",
            "request_id": "req_beta_001",
            "response_time_ms": 42,
            "records_returned": 5,
            "data_isolation": "verified"
        }
    }
]

# Orchestration reliability logs
ORCHESTRATION_RELIABILITY_LOGS = [
    {
        "timestamp": "2024-05-08T10:30:00Z",
        "level": "INFO",
        "event": "workflow_started",
        "data": {
            "workflow_id": "wf_demo_002",
            "type": "delay_handling",
            "tenant_id": "demo_fleet",
            "retry_policy": {
                "max_retries": 3,
                "backoff_strategy": "exponential",
                "retry_delay_seconds": 30
            }
        }
    },
    {
        "timestamp": "2024-05-08T10:30:15Z",
        "level": "WARNING",
        "event": "step_retry",
        "data": {
            "workflow_id": "wf_demo_002",
            "step": "notify_customer",
            "attempt": 1,
            "error": "Customer service API timeout",
            "retry_delay": 30,
            "next_attempt": "2024-05-08T10:30:45Z"
        }
    },
    {
        "timestamp": "2024-05-08T10:30:45Z",
        "level": "INFO",
        "event": "step_retry_success",
        "data": {
            "workflow_id": "wf_demo_002",
            "step": "notify_customer",
            "attempt": 2,
            "success": True,
            "retry_duration": 30
        }
    },
    {
        "timestamp": "2024-05-08T10:31:00Z",
        "level": "INFO",
        "event": "workflow_completed",
        "data": {
            "workflow_id": "wf_demo_002",
            "status": "success",
            "total_duration_seconds": 120,
            "retries_attempted": 1,
            "retries_successful": 1,
            "reliability_metrics": {
                "success_rate": 0.95,
                "average_retry_time": 30,
                "circuit_breaker_status": "closed"
            }
        }
    }
]

def get_realistic_demo_logs() -> Dict[str, Any]:
    """Get all realistic demo logs."""
    return {
        "optimization_logs": OPTIMIZATION_DEMO_LOGS,
        "workflow_traces": WORKFLOW_EXECUTION_TRACES,
        "rolling_optimization": ROLLING_OPTIMIZATION_LOGS,
        "tenant_isolation": TENANT_ISOLATION_LOGS,
        "orchestration_reliability": ORCHESTRATION_RELIABILITY_LOGS
    }

def format_log_for_display(log_entry: Dict[str, Any]) -> str:
    """Format log entry for display."""
    timestamp = log_entry["timestamp"]
    level = log_entry["level"]
    event = log_entry["event"]
    data = json.dumps(log_entry["data"], indent=2)
    
    return f"[{timestamp}] {level}: {event}\n{data}\n"

def generate_demo_scenario() -> Dict[str, Any]:
    """Generate a complete demo scenario."""
    return {
        "scenario": "Complete Fleet Operations Demo",
        "tenant_id": "demo_fleet",
        "timeline": {
            "start_time": "2024-05-08T09:00:00Z",
            "end_time": "2024-05-08T12:00:00Z",
            "duration_hours": 3
        },
        "events": [
            {"time": "09:15", "type": "truck_breakdown", "severity": "high"},
            {"time": "09:30", "type": "optimization_request", "trigger": "breakdown"},
            {"time": "10:00", "type": "driver_reassignment", "status": "completed"},
            {"time": "10:30", "type": "load_optimization", "status": "running"},
            {"time": "11:00", "type": "rolling_optimization", "trigger": "new_load"},
            {"time": "11:30", "type": "approval_workflow", "status": "pending"}
        ],
        "metrics": {
            "optimizations_run": 3,
            "workflows_completed": 2,
            "cost_savings": 892.50,
            "utilization_improvement": 0.15,
            "on_time_delivery_rate": 0.94
        }
    }

if __name__ == "__main__":
    # Display realistic demo logs
    logs = get_realistic_demo_logs()
    
    print("=== REALISTIC OPTIMIZATION LOGS ===")
    for log in logs["optimization_logs"]:
        print(format_log_for_display(log))
    
    print("\n=== WORKFLOW EXECUTION TRACES ===")
    for log in logs["workflow_traces"]:
        print(f"Workflow {log['workflow_id']} - {log.get('step', 'trigger')}: {log.get('status', 'completed')}")
        if 'result' in log:
            print(f"Result: {json.dumps(log['result'], indent=2)}")
        print()
    
    print("\n=== ROLLING OPTIMIZATION LOGS ===")
    for log in logs["rolling_optimization"]:
        print(format_log_for_display(log))
    
    print("\n=== TENANT ISOLATION LOGS ===")
    for log in logs["tenant_isolation"]:
        print(format_log_for_display(log))
    
    print("\n=== ORCHESTRATION RELIABILITY LOGS ===")
    for log in logs["orchestration_reliability"]:
        print(format_log_for_display(log))
    
    print("\n=== COMPLETE DEMO SCENARIO ===")
    scenario = generate_demo_scenario()
    print(json.dumps(scenario, indent=2))
