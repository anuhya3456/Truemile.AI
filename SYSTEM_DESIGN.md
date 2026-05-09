# TrueMile Fleet Optimization System - System Design

## Overview

TrueMile is an AI-powered trucking dispatch optimization platform that demonstrates scalable backend engineering, event-driven architecture, and operational AI orchestration. The system is designed to showcase modern engineering practices for a founding engineer interview at an operational AI startup.

## Architecture Philosophy

### Design Principles

1. **Event-Driven Architecture**: All major operations are triggered by events, enabling loose coupling and scalability
2. **Multi-Tenant Isolation**: Clean separation of fleet data with tenant-scoped operations
3. **Human-in-the-Loop**: Critical operational decisions require human approval
4. **Recommendation-First**: AI provides recommendations rather than autonomous decisions
5. **Observable**: Comprehensive logging, metrics, and monitoring throughout the system

### Engineering Tradeoffs

| Decision | Rationale | Tradeoff |
|-----------|------------|-----------|
| **Modular Monolith** | Easier deployment and understanding for interviews | Less isolation than true microservices |
| **In-Memory Event Bus** | Simplifies setup and demonstrates core concepts | No persistence, limited scalability |
| **PostgreSQL + Redis** | Production-ready with good performance | Requires additional infrastructure |
| **FastAPI + SQLAlchemy** | Modern async Python with excellent performance | Learning curve for team |
| **Structured Logging** | Enables observability and debugging | Additional complexity in logging setup |

## System Components

### 1. Integration Layer (`integrations/`)

**Purpose**: Simulate external systems for realistic data flow

**Components**:
- **Samsara ELD Client**: Vehicle telemetry, GPS positions, HOS data
- **Makalu TMS Client**: Load management, assignments, customer data

**Key Features**:
- Async API calls with proper error handling
- Mock data generation for realistic scenarios
- Rate limiting and retry logic
- Structured logging for integration monitoring

### 2. Event System (`events/`)

**Purpose**: Central event bus for decoupled communication

**Components**:
- **Event Bus**: Async event publishing and consumption
- **Event Handlers**: Business logic for different event types
- **Event Registry**: Type-safe event registration

**Event Types**:
- `TruckBreakdownEvent`: Vehicle failure notifications
- `DriverUnavailableEvent`: Driver availability changes
- `LoadCreatedEvent`: New load opportunities
- `DelayDetectedEvent`: Delivery delays
- `OptimizationRequestedEvent`: Manual or automatic optimization triggers
- `ApprovalReceivedEvent`: Human approval actions
- `HOSViolationRiskEvent`: Hours of Service compliance issues

### 3. Optimization Engine (`optimization/`)

**Purpose**: Generate optimal driver-truck-load assignments

**Components**:
- **Assignment Scoring**: Multi-factor scoring algorithm
- **Route Optimizer**: Multi-stop route planning
- **Fleet Rebalancing**: System-wide optimization

**Scoring Factors**:
- **Revenue per Mile (RPM)**: Financial optimization
- **Deadhead Miles**: Empty distance minimization
- **HOS Compliance**: Legal constraint satisfaction
- **Driver Preferences**: Home-time and route preferences
- **Schedule Continuity**: Minimize driver disruption
- **Equipment Utilization**: Asset efficiency

**Optimization Types**:
- **Load Assignment**: Best driver-truck for specific load
- **Fleet Rebalancing**: System-wide reoptimization
- **Route Optimization**: Multi-load route planning

### 4. Orchestration Engine (`orchestration/`)

**Purpose**: Coordinate complex operational workflows

**Components**:
- **Workflow Engine**: Step-based execution engine
- **Workflow Builder**: Fluent API for workflow creation
- **Step Types**: Task, Condition, Approval steps

**Workflow Types**:
- **Truck Breakdown Recovery**: Handle vehicle failures
- **Driver Reassignment**: Replace unavailable drivers
- **Delay Handling**: Manage delivery delays
- **Revenue Gap Filling**: Find additional load opportunities
- **Broker Negotiation**: Automated rate negotiation
- **Schedule Repair**: Fix disrupted schedules
- **HOS Compliance**: Ensure legal operation
- **Maintenance Scheduling**: Preventive maintenance

### 5. State Management (`services/`)

**Purpose**: Maintain real-time operational state

**Components**:
- **State Engine**: Centralized state management
- **Approval Service**: Human-in-the-loop coordination
- **Cache Management**: Redis-based state caching

**State Entities**:
- Fleet status and configuration
- Truck locations and availability
- Driver status and HOS compliance
- Load assignments and schedules
- Active workflows and approvals

### 6. API Layer (`api/`)

**Purpose**: RESTful interface for system operations

**Endpoints**:
- **Events**: Event ingestion and processing
- **Optimization**: Trigger and retrieve optimizations
- **Fleet**: Fleet, driver, and truck management
- **Loads**: Load and assignment management
- **Approvals**: Human approval workflows
- **Workflows**: Workflow execution and monitoring
- **Metrics**: System performance and operational metrics

### 7. Database Layer (`models/`, `repositories/`)

**Purpose**: Persistent data storage with clean separation

**Models**:
- **Fleet Models**: Fleets, terminals, trucks, drivers
- **Operations Models**: Loads, assignments, events
- **Workflow Models**: Workflows, steps, approvals

**Features**:
- Multi-tenant data isolation
- Audit trails with timestamps
- Soft deletes for data integrity
- Proper indexing for performance

## Data Flow

### Event-Driven Flow

```mermaid
graph TD
    A[External Event] --> B[Event Bus]
    B --> C[Event Handler]
    C --> D[State Update]
    C --> E[Workflow Trigger]
    E --> F[Optimization Engine]
    F --> G[Recommendation]
    G --> H[Approval Required]
    H --> I[Human Approval]
    I --> J[Action Execution]
    J --> K[System Update]
```

### Optimization Flow

```mermaid
graph TD
    A[Optimization Request] --> B[Data Collection]
    B --> C[Constraint Analysis]
    C --> D[Candidate Generation]
    D --> E[Scoring Algorithm]
    E --> F[Ranking & Selection]
    F --> G[Recommendation Generation]
    G --> H[Human Review]
    H --> I[Implementation]
```

## Scalability Considerations

### Current Limitations

1. **Single Process**: Limited by single Python process
2. **In-Memory Events**: No persistence across restarts
3. **Database Connections**: Limited connection pool
4. **Synchronous Steps**: Some workflows block execution

### Scaling Strategies

#### Horizontal Scaling

1. **Event Bus**: Replace with Apache Kafka
   - Benefits: Persistence, replay, partitioning
   - Implementation: Kafka producers/consumers
   - Complexity: Additional infrastructure

2. **Application Servers**: Load balanced FastAPI instances
   - Benefits: Increased throughput, redundancy
   - Implementation: Nginx + Gunicorn
   - Complexity: Session management

3. **Database**: Read replicas and sharding
   - Benefits: Query performance, data distribution
   - Implementation: PostgreSQL streaming replication
   - Complexity: Data consistency

#### Performance Optimization

1. **Caching**: Redis for frequently accessed data
   - Driver locations and status
   - Optimization results
   - Workflow state

2. **Background Jobs**: Celery for async processing
   - Event processing
   - Optimization calculations
   - Report generation

3. **Connection Pooling**: Efficient database connections
   - SQLAlchemy async pool
   - Connection limits and timeouts
   - Health monitoring

## Reliability Engineering

### Error Handling

1. **Structured Exceptions**: Custom exception hierarchy
2. **Retry Logic**: Exponential backoff for transient failures
3. **Circuit Breakers**: Prevent cascade failures
4. **Dead Letter Queues**: Handle failed events

### Monitoring

1. **Structured Logging**: JSON logs with correlation IDs
2. **Metrics Collection**: Prometheus-compatible metrics
3. **Health Checks**: Component health monitoring
4. **Alerting**: Threshold-based notifications

### Data Consistency

1. **Transactions**: Database consistency for related operations
2. **Idempotency**: Safe retry of operations
3. **Eventual Consistency**: Acceptable for some operations
4. **Audit Trails**: Complete change history

## Security Considerations

### Current Implementation

1. **Multi-Tenant Isolation**: Tenant-scoped data access
2. **Input Validation**: Pydantic schemas for all inputs
3. **SQL Injection Prevention**: SQLAlchemy ORM usage
4. **CORS Configuration**: Proper cross-origin setup

### Production Enhancements

1. **Authentication**: JWT-based user authentication
2. **Authorization**: Role-based access control
3. **API Rate Limiting**: Prevent abuse
4. **Data Encryption**: Sensitive data protection
5. **Audit Logging**: Security event tracking

## Performance Characteristics

### Response Times

- **API Endpoints**: < 200ms for cached data, < 1s for complex queries
- **Optimization**: 2-5 seconds for load assignment, 10-30s for fleet rebalancing
- **Event Processing**: < 100ms per event
- **Workflow Execution**: 5-60 seconds depending on complexity

### Throughput

- **API Requests**: 100+ requests/second per instance
- **Event Processing**: 1000+ events/second
- **Concurrent Optimizations**: 10+ simultaneous optimizations
- **Active Workflows**: 100+ concurrent workflows

### Resource Usage

- **Memory**: 512MB - 2GB per instance
- **CPU**: 1-4 cores per instance
- **Database**: 10-50 connections per instance
- **Redis**: 100-500 concurrent connections

## Testing Strategy

### Unit Testing

1. **Model Tests**: Database model validation
2. **Service Tests**: Business logic verification
3. **Repository Tests**: Data access layer testing
4. **Integration Tests**: Component interaction testing

### Integration Testing

1. **API Tests**: Endpoint functionality
2. **Event Bus Tests**: Event publishing/consumption
3. **Database Tests**: Migration and data integrity
4. **External Integration Tests**: Mock external systems

### Performance Testing

1. **Load Testing**: Concurrent user simulation
2. **Stress Testing**: System limit identification
3. **Endurance Testing**: Long-running stability
4. **Scalability Testing**: Horizontal scaling validation

## Deployment Architecture

### Development

```mermaid
graph TD
    A[Developer Machine] --> B[Docker Compose]
    B --> C[PostgreSQL Container]
    B --> D[Redis Container]
    B --> E[FastAPI Container]
    B --> F[Nginx Container]
```

### Production

```mermaid
graph TD
    A[Load Balancer] --> B[API Servers]
    B --> C[PostgreSQL Primary]
    B --> D[PostgreSQL Replicas]
    B --> E[Redis Cluster]
    B --> F[Kafka Cluster]
    G[Monitoring Stack] --> B
    H[Logging Stack] --> B
```

## Future Enhancements

### Short Term (1-3 months)

1. **Real Kafka Integration**: Replace in-memory event bus
2. **Background Workers**: Celery for async processing
3. **Enhanced Monitoring**: Prometheus + Grafana
4. **API Authentication**: JWT-based security

### Medium Term (3-6 months)

1. **Machine Learning**: Advanced optimization algorithms
2. **Real-time Tracking**: WebSocket-based updates
3. **Mobile Application**: Driver companion app
4. **Advanced Analytics**: Business intelligence dashboard

### Long Term (6-12 months)

1. **Microservices**: Split into specialized services
2. **Edge Computing**: On-premises optimization
3. **Blockchain Integration**: Smart contracts for payments
4. **AI/ML Platform**: Custom model training

## Conclusion

The TrueMile Fleet Optimization System demonstrates modern backend engineering practices with a focus on:

- **Scalable Architecture**: Event-driven, multi-tenant design
- **Operational AI**: Practical AI integration with human oversight
- **Production Readiness**: Comprehensive error handling, monitoring, and testing
- **Engineering Tradeoffs**: Explicit decisions with clear reasoning

The system is designed to be interview-ready while showcasing the technical depth and architectural thinking expected of a founding engineer at an operational AI startup.
