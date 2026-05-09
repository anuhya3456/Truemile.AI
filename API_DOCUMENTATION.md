# TrueMile Fleet Optimization API Documentation

## Overview

The TrueMile Fleet Optimization API provides RESTful endpoints for managing fleet operations, optimization workflows, and real-time monitoring. The API follows REST principles with JSON responses and proper HTTP status codes.

## Base URL

```
Development: http://localhost:8000/api/v1
Production: https://api.truemile.com/api/v1
```

## Authentication

Currently, the API uses tenant-based isolation via the `X-Tenant-ID` header. Production deployment will include JWT-based authentication.

```http
X-Tenant-ID: your-tenant-id
```

## Common Response Format

### Success Response

```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": { ... }
}
```

### Error Response

```json
{
  "success": false,
  "error": "error_type",
  "message": "Human-readable error message",
  "details": { ... }
}
```

### Paginated Response

```json
{
  "items": [ ... ],
  "total": 150,
  "page": 1,
  "size": 50,
  "pages": 3
}
```

## Endpoints

### Events

#### Create Event

```http
POST /events
Content-Type: application/json

{
  "event_id": "event_123456",
  "event_type": "truck_breakdown",
  "source": "samsara",
  "entity_type": "truck",
  "entity_id": "TRK001",
  "event_data": {
    "breakdown_type": "engine_failure",
    "severity": "high",
    "location": {
      "city": "Chicago",
      "state": "IL",
      "lat": 41.8781,
      "lng": -87.6298
    }
  },
  "correlation_id": "corr_123456"
}
```

#### Create Batch Events

```http
POST /events/batch
Content-Type: application/json

{
  "events": [
    { ...event1... },
    { ...event2... }
  ]
}
```

#### List Events

```http
GET /events?page=1&size=50&event_type=truck_breakdown&entity_type=truck
```

Query Parameters:
- `page` (int): Page number (default: 1)
- `size` (int): Page size (default: 50, max: 100)
- `event_type` (string): Filter by event type
- `entity_type` (string): Filter by entity type
- `entity_id` (string): Filter by entity ID
- `processing_status` (string): Filter by processing status

#### Get Event

```http
GET /events/{event_id}
```

#### Mark Event Processed

```http
PUT /events/{event_id}/process
```

#### Get Event Statistics

```http
GET /events/stats/summary
```

Response:
```json
{
  "total_events": 1500,
  "pending_events": 25,
  "processing_events": 10,
  "completed_events": 1465,
  "failed_events": 0,
  "processing_rate": 98.5,
  "average_processing_time": 2.3
}
```

### Optimization

#### Run Optimization

```http
POST /optimization/run
Content-Type: application/json

{
  "optimization_type": "load_assignment",
  "parameters": {
    "load_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  "constraints": {
    "max_deadhead_miles": 100,
    "min_driver_rating": 85
  },
  "priority": "high",
  "max_results": 10
}
```

#### Rebalance Fleet

```http
POST /optimization/fleet/{fleet_id}/rebalance?time_window_hours=24
```

#### Optimize Load Assignment

```http
POST /optimization/load/{load_id}/assign?max_candidates=50
```

#### Optimize Route

```http
POST /optimization/route/optimize?load_ids=id1,id2,id3&start_location=41.8781,-87.6298
```

#### Get Optimization History

```http
GET /optimization/history?page=1&size=50&optimization_type=load_assignment
```

#### Get Optimization Metrics

```http
GET /optimization/metrics?fleet_id={fleet_id}&time_range_hours=24
```

### Fleet Management

#### Create Fleet

```http
POST /fleet
Content-Type: application/json

{
  "name": "TrueMile Fleet Operations",
  "code": "TM001",
  "description": "Main fleet for TrueMile operations",
  "max_driving_hours_per_day": 11.0,
  "max_on_duty_hours_per_day": 14.0,
  "max_driving_hours_per_week": 60.0,
  "optimization_enabled": true,
  "auto_reoptimize": true,
  "reoptimize_interval_minutes": 60
}
```

#### List Fleets

```http
GET /fleet?page=1&size=50&status=active
```

#### Get Fleet

```http
GET /fleet/{fleet_id}
```

#### Update Fleet

```http
PUT /fleet/{fleet_id}
Content-Type: application/json

{
  "optimization_enabled": false,
  "auto_reoptimize": false
}
```

#### Get Fleet Schedule

```http
GET /fleet/{fleet_id}/schedule?date_from=2026-05-08&date_to=2026-05-09
```

#### Create Driver

```http
POST /fleet/{fleet_id}/drivers
Content-Type: application/json

{
  "employee_id": "EMP0001",
  "first_name": "John",
  "last_name": "Smith",
  "phone": "555-123-4567",
  "email": "john.smith@truemile.com",
  "cdl_number": "CDL123456789",
  "cdl_state": "IL",
  "hazmat_endorsement": true,
  "home_terminal_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### List Drivers

```http
GET /fleet/{fleet_id}/drivers?page=1&size=50&status=available&available=true
```

#### Get Driver

```http
GET /fleet/{fleet_id}/drivers/{driver_id}
```

#### Update Driver

```http
PUT /fleet/{fleet_id}/drivers/{driver_id}
Content-Type: application/json

{
  "status": "off_duty",
  "hazmat_endorsement": false
}
```

#### Create Truck

```http
POST /fleet/{fleet_id}/trucks
Content-Type: application/json

{
  "unit_number": "TRK001",
  "license_plate": "ABC1234",
  "vin": "1FT8W3BT8EEA12345",
  "make": "Freightliner",
  "model": "Cascadia",
  "year": 2022,
  "capacity_weight": 45000,
  "trailer_type": "dry_van",
  "hazmat_certified": true,
  "home_terminal_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### List Trucks

```http
GET /fleet/{fleet_id}/trucks?page=1&size=50&status=available&available=true
```

#### Get Truck

```http
GET /fleet/{fleet_id}/trucks/{truck_id}
```

#### Update Truck

```http
PUT /fleet/{fleet_id}/trucks/{truck_id}
Content-Type: application/json

{
  "status": "maintenance",
  "fuel_level": 25.5
}
```

#### Get Fleet Metrics

```http
GET /fleet/{fleet_id}/metrics?time_range_hours=24
```

### Load Management

#### Create Load

```http
POST /loads
Content-Type: application/json

{
  "load_number": "LD001234",
  "reference_number": "REF0001",
  "customer_name": "Acme Corporation",
  "fleet_id": "550e8400-e29b-41d4-a716-446655440000",
  "origin_terminal_id": "550e8400-e29b-41d4-a716-446655440000",
  "origin_address": "123 Main St",
  "origin_city": "Chicago",
  "origin_state": "IL",
  "origin_zip": "60601",
  "origin_latitude": 41.8781,
  "origin_longitude": -87.6298,
  "destination_address": "456 Oak Ave",
  "destination_city": "Boston",
  "destination_state": "MA",
  "destination_zip": "02101",
  "destination_latitude": 42.3601,
  "destination_longitude": -71.0589,
  "weight": 25000,
  "commodity_type": "Electronics",
  "hazardous_material": false,
  "required_equipment": "dry_van",
  "priority": "normal",
  "revenue": 2500.00,
  "estimated_miles": 1000
}
```

#### List Loads

```http
GET /loads?page=1&size=50&fleet_id={fleet_id}&status=confirmed&priority=high&unassigned=true
```

#### Get Load

```http
GET /loads/{load_id}
```

#### Update Load

```http
PUT /loads/{load_id}
Content-Type: application/json

{
  "status": "assigned",
  "priority": "high",
  "actual_miles": 1050
}
```

#### Delete Load

```http
DELETE /loads/{load_id}
```

#### Create Assignment

```http
POST /loads/{load_id}/assignments
Content-Type: application/json

{
  "assignment_number": "AS001234",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "truck_id": "550e8400-e29b-41d4-a716-446655440000",
  "estimated_pickup_time": "2026-05-08T10:00:00Z",
  "estimated_delivery_time": "2026-05-09T18:00:00Z",
  "driver_pay": 500.00
}
```

#### List Load Assignments

```http
GET /loads/{load_id}/assignments
```

#### Get Assignment

```http
GET /loads/{load_id}/assignments/{assignment_id}
```

#### Update Assignment

```http
PUT /loads/{load_id}/assignments/{assignment_id}
Content-Type: application/json

{
  "status": "approved",
  "actual_pickup_time": "2026-05-08T10:30:00Z"
}
```

#### Approve Assignment

```http
POST /loads/{load_id}/assignments/{assignment_id}/approve
```

#### List Unassigned Loads

```http
GET /loads/unassigned?page=1&size=50&priority=high
```

#### Get Load Statistics

```http
GET /loads/stats/summary?fleet_id={fleet_id}&time_range_hours=24
```

### Approvals

#### Create Approval Request

```http
POST /approvals
Content-Type: application/json

{
  "approval_type": "driver_reassignment",
  "title": "Driver Reassignment for Load LD001234",
  "description": "Request approval to reassign driver due to truck breakdown",
  "request_data": {
    "load_id": "550e8400-e29b-41d4-a716-446655440000",
    "current_driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "replacement_driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "reason": "truck_breakdown"
  },
  "required_approvers": 1,
  "auto_approve_after_minutes": 30
}
```

#### List Approvals

```http
GET /approvals?page=1&size=50&approval_type=driver_reassignment&status=pending
```

#### Get Approval

```http
GET /approvals/{approval_id}
```

#### Update Approval

```http
PUT /approvals/{approval_id}
Content-Type: application/json

{
  "status": "approved",
  "comments": "Approved due to emergency situation"
}
```

#### Approve Request

```http
POST /approvals/{approval_id}/approve?comments=Emergency approval granted
```

#### Reject Request

```http
POST /approvals/{approval_id}/reject?comments=Not approved at this time
```

#### Get Pending Approvals Count

```http
GET /approvals/pending/count?approval_type=driver_reassignment
```

#### Get Approval Statistics

```http
GET /approvals/stats/summary?time_range_hours=24
```

### Workflows

#### List Workflows

```http
GET /workflows?page=1&size=50&workflow_type=truck_breakdown_recovery&status=running
```

#### Get Workflow

```http
GET /workflows/{workflow_id}
```

#### Execute Workflow

```http
POST /workflows/{workflow_type}/execute
Content-Type: application/json

{
  "trigger_event": {
    "event_type": "truck_breakdown",
    "entity_id": "TRK001",
    "data": {
      "breakdown_type": "engine_failure",
      "severity": "high"
    }
  },
  "initial_data": {
    "priority": "high",
    "escalation_required": true
  }
}
```

#### Get Workflow Status

```http
GET /workflows/{workflow_id}/status
```

#### Cancel Workflow

```http
POST /workflows/{workflow_id}/cancel?reason=No longer needed
```

#### List Active Workflows

```http
GET /workflows/active/list
```

#### List Workflow Types

```http
GET /workflows/types/list
```

#### Get Workflow Statistics

```http
GET /workflows/stats/summary?time_range_hours=24
```

### Metrics

#### Get System Metrics

```http
GET /metrics/system?time_range_hours=24
```

Response:
```json
{
  "total_events_processed": 15420,
  "events_processing_rate": 642.5,
  "active_workflows": 8,
  "completed_workflows_today": 42,
  "optimization_runs_today": 18,
  "average_optimization_time": 3.2,
  "pending_approvals": 12,
  "system_uptime_seconds": 86400
}
```

#### Get Fleet Metrics

```http
GET /metrics/fleet/{fleet_id}?time_range_hours=24
```

Response:
```json
{
  "total_trucks": 50,
  "available_trucks": 12,
  "total_drivers": 45,
  "available_drivers": 8,
  "active_assignments": 38,
  "pending_assignments": 5,
  "completed_assignments_today": 12,
  "total_revenue_today": 15420.50,
  "average_rpm": 2.85,
  "on_time_percentage": 94.5,
  "utilization_rate": 76.0
}
```

#### Get Dashboard Metrics

```http
GET /metrics/dashboard?fleet_id={fleet_id}&time_range_hours=24
```

#### Get System Alerts

```http
GET /metrics/alerts?severity=high&limit=50
```

#### Get Performance Metrics

```http
GET /metrics/performance?metric_type=optimization&time_range_hours=24
```

#### Get System Health

```http
GET /metrics/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2026-05-08T15:30:00Z",
  "uptime_seconds": 86400,
  "version": "1.0.0",
  "components": {
    "database": {
      "status": "healthy",
      "response_time_ms": 15,
      "connections": 25
    },
    "redis": {
      "status": "healthy",
      "response_time_ms": 2,
      "memory_usage": "45%"
    },
    "optimization_engine": {
      "status": "healthy",
      "active_optimizations": 2,
      "queue_size": 0
    }
  },
  "metrics": {
    "requests_per_minute": 25.5,
    "average_response_time_ms": 145,
    "error_rate": 0.008,
    "cpu_usage": "35%",
    "memory_usage": "68%"
  }
}
```

## Error Codes

| HTTP Status | Error Code | Description |
|-------------|-------------|-------------|
| 400 | BAD_REQUEST | Invalid request parameters |
| 401 | UNAUTHORIZED | Authentication required |
| 403 | FORBIDDEN | Insufficient permissions |
| 404 | NOT_FOUND | Resource not found |
| 409 | CONFLICT | Resource already exists |
| 422 | VALIDATION_ERROR | Request validation failed |
| 429 | RATE_LIMITED | Too many requests |
| 500 | INTERNAL_ERROR | Server error |
| 503 | SERVICE_UNAVAILABLE | Service temporarily unavailable |

## Rate Limiting

- **Default Limit**: 100 requests per minute per tenant
- **Burst Limit**: 200 requests per minute per tenant
- **Headers**: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`

## SDK Examples

### Python (requests)

```python
import requests

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
TENANT_ID = "your-tenant-id"
HEADERS = {
    "X-Tenant-ID": TENANT_ID,
    "Content-Type": "application/json"
}

# Create a load
load_data = {
    "load_number": "LD001234",
    "customer_name": "Acme Corp",
    "origin_city": "Chicago",
    "origin_state": "IL",
    "destination_city": "Boston",
    "destination_state": "MA",
    "weight": 25000,
    "revenue": 2500.00
}

response = requests.post(
    f"{BASE_URL}/loads",
    json=load_data,
    headers=HEADERS
)

if response.status_code == 200:
    load = response.json()
    print(f"Created load: {load['id']}")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

### JavaScript (fetch)

```javascript
const BASE_URL = "http://localhost:8000/api/v1";
const TENANT_ID = "your-tenant-id";

const headers = {
    "X-Tenant-ID": TENANT_ID,
    "Content-Type": "application/json"
};

// Create a load
const loadData = {
    load_number: "LD001234",
    customer_name: "Acme Corp",
    origin_city: "Chicago",
    origin_state: "IL",
    destination_city: "Boston",
    destination_state: "MA",
    weight: 25000,
    revenue: 2500.00
};

fetch(`${BASE_URL}/loads`, {
    method: "POST",
    headers: headers,
    body: JSON.stringify(loadData)
})
.then(response => response.json())
.then(data => console.log("Created load:", data))
.catch(error => console.error("Error:", error));
```

## Testing

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Create event
curl -X POST http://localhost:8000/api/v1/events \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: default" \
  -d '{
    "event_id": "test_event_001",
    "event_type": "truck_breakdown",
    "source": "test",
    "entity_type": "truck",
    "entity_id": "TRK001",
    "event_data": {"severity": "high"}
  }'

# Get fleet metrics
curl http://localhost:8000/api/v1/metrics/fleet/550e8400-e29b-41d4-a716-446655440000?time_range_hours=24 \
  -H "X-Tenant-ID: default"
```

### Using Postman

1. Import the OpenAPI specification from `/docs`
2. Set the `X-Tenant-ID` header to `default`
3. Use the collection to test various endpoints

## WebSocket API

### Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = function() {
    console.log('Connected to TrueMile WebSocket');
    
    // Authenticate
    ws.send(JSON.stringify({
        type: 'auth',
        data: {
            tenant_id: 'default',
            token: 'your-token'
        }
    }));
};

ws.onmessage = function(event) {
    const message = JSON.parse(event.data);
    console.log('Received:', message);
};
```

### Real-time Events

```javascript
// Subscribe to events
ws.send(JSON.stringify({
    type: 'subscribe',
    data: {
        event_types: ['truck_breakdown', 'driver_unavailable'],
        fleet_id: 'your-fleet-id'
    }
}));
```

## OpenAPI Specification

The complete OpenAPI 3.0 specification is available at:
- Development: `http://localhost:8000/docs`
- Production: `https://api.truemile.com/docs`

## Support

For API support and questions:
- Documentation: https://docs.truemile.com
- Email: api-support@truemile.com
- Status Page: https://status.truemile.com
