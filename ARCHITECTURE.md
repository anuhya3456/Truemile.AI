# Operational AI Fleet Optimization Platform - Architecture

## System Overview

The Operational AI Fleet Optimization Platform is an event-driven, real-time system that continuously optimizes fleet operations through intelligent assignment of drivers, trucks, and loads. The architecture combines streaming data from external systems with AI-powered optimization engines and human-in-the-loop workflows to deliver optimal fleet schedules.

## Architecture Diagram

```mermaid
graph TB
    %% External Data Sources
    subgraph "External Systems"
        MT[Makalu TMS<br/>Load Management<br/>Assignment Data]
        SE[Samsara ELD<br/>Real-time Telemetry<br/>HOS Tracking]
    end

    %% Integration Layer
    subgraph "Integration Layer"
        direction TB
        IL[Integration Layer<br/>API Adapters<br/>Data Normalization]
        MT --> IL
        SE --> IL
    end

    %% Event-Driven Core
    subgraph "Event-Driven Core"
        direction TB
        EB[Event Bus<br/>Redis Streams<br/>Async Processing]
        IL --> EB
    end

    %% Operational Intelligence
    subgraph "Operational Intelligence"
        direction TB
        OSE[Operational State Engine<br/>Real-time State<br/>Redis Cache]
        OE[Optimization Engine<br/>Multi-factor Scoring<br/>Rolling Optimization]
        
        EB --> OSE
        EB --> OE
        OSE --> OE
    end

    %% Workflow Orchestration
    subgraph "Workflow Orchestration"
        direction TB
        OL[Orchestration Layer<br/>Workflow Engine<br/>State Machines]
        HAW[Human Approval Workflow<br/>Approval Gates<br/>Escalation Paths]
        
        OSE --> OL
        OE --> OL
        OL --> HAW
        HAW --> OL
    end

    %% Output & Feedback
    subgraph "Output & Feedback"
        direction TB
        UFS[Updated Fleet Schedule<br/>Optimized Assignments<br/>TMS Integration]
        
        OL --> UFS
        UFS --> MT
        UFS --> EB
    end

    %% Data Persistence
    subgraph "Data Layer"
        direction TB
        PG[(PostgreSQL<br/>Transactional Data)]
        RD[(Redis<br/>State Cache<br/>Event Streams)]
        
        EB --> RD
        OSE --> RD
        OE --> PG
        OL --> PG
    end

    %% Styling
    classDef external fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef integration fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef eventSystem fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef intelligence fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef workflow fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef output fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    classDef data fill:#f5f5f5,stroke:#424242,stroke-width:2px

    class MT,SE external
    class IL integration
    class EB eventSystem
    class OSE,OE intelligence
    class OL,HAW workflow
    class UFS output
    class PG,RD data
```

## Architecture Components

### External Systems Integration

**Makalu TMS Integration** (`app/integrations/makalu_client.py`)
- Primary source of load data, customer requirements, and assignment records
- Bidirectional sync for optimized schedules
- Handles load creation, updates, and assignment management
- Simulated API with realistic data patterns for demonstration

**Samsara ELD Integration** (`app/integrations/samsara_client.py`)
- Real-time vehicle telemetry and location data
- Driver Hours of Service (HOS) compliance monitoring
- Vehicle diagnostics and maintenance alerts
- Fleet-wide visibility into operational status

### Integration Layer

The integration layer normalizes data from disparate external systems into a unified event stream. It handles:
- API authentication and rate limiting
- Data transformation and validation
- Error handling and retry logic
- Event enrichment with tenant context

### Event Bus

**Core Architecture** (`app/events/event_bus.py`)
- Redis-based streaming event bus for high-throughput async processing
- Event-driven decoupling of system components
- Persistent event storage for audit trails and replay capability
- Tenant-isolated event streams for multi-tenancy

**Event Flow Pattern**
```
External Event → Integration Layer → Event Bus → State Engine → Optimization Engine → Orchestration → Approval → Schedule Update
```

### Event Flow Architecture

### 1. Data Ingestion Flow
```
External System → Integration Adapter → Event Normalization → Event Bus Publication
```

### 2. State Update Flow
```
Event Bus → State Engine → State Validation → Redis Cache → Change Notifications
```

### 3. Optimization Trigger Flow
```
State Change → Optimization Engine → Constraint Evaluation → Scoring → Recommendation Generation
```

### 4. Workflow Execution Flow
```
Optimization Result → Workflow Trigger → Step Execution → Approval Gates → Action Execution
```

### 5. Schedule Update Flow
```
Workflow Completion → TMS Integration → Schedule Update → Event Publication → Feedback Loop
```

## Optimization Workflow

### Rolling Optimization Strategy

The system employs continuous rolling optimization rather than batch processing:

1. **Event-Driven Triggers**
   - New load creation
   - Driver availability changes
   - Vehicle status updates
   - Schedule deviations

2. **Incremental Optimization**
   - Focus on affected subset of operations
   - Minimize disruption to existing assignments
   - Preserve driver continuity when possible

3. **Multi-Objective Scoring**
   - Weighted scoring across multiple factors
   - Configurable business priorities
   - Real-time constraint validation

### Optimization Pipeline

```mermaid
graph LR
    subgraph "Optimization Pipeline"
        A[Event Trigger] --> B[Resource Identification]
        B --> C[Constraint Filtering]
        C --> D[Assignment Generation]
        D --> E[Multi-Factor Scoring]
        E --> F[Ranking & Selection]
        F --> G[Validation]
        G --> H[Recommendation Output]
    end
```

### Operational State Engine

**State Management** (`app/services/state_engine.py`)
- Centralized real-time state management for drivers, trucks, and assignments
- Redis-backed state cache with persistence to PostgreSQL
- State change notifications and consistency checks
- Multi-tenant state isolation

**State Models**
- **DriverState**: Availability, HOS status, location, preferences
- **TruckState**: Location, fuel level, maintenance status, capabilities
- **AssignmentState**: Active assignments, progress tracking, exception handling

### Optimization Engine

**Multi-Factor Optimization** (`app/optimization/engine.py`)
- Real-time load assignment optimization with weighted scoring
- Rolling optimization for continuous improvement
- Fleet rebalancing and route optimization
- Constraint satisfaction (HOS, equipment compatibility, capacity)

**Optimization Factors**
- **Revenue per Mile (RPM)**: Economic efficiency
- **Deadhead Minimization**: Empty miles reduction
- **HOS Compliance**: Regulatory requirements
- **Driver Preference**: Retention and satisfaction
- **Continuity**: Assignment consistency
- **Utilization**: Asset efficiency

## Orchestration Workflow

### Workflow State Machine

Each workflow follows a deterministic state machine pattern:

1. **Trigger Detection**
   - Event pattern matching
   - Context validation
   - Workflow instantiation

2. **Step Execution**
   - Sequential step processing
   - Dependency resolution
   - Error handling and retry

3. **Approval Gates**
   - Human-in-the-loop validation
   - Escalation paths
   - Timeout handling

4. **Completion & Cleanup**
   - Final state validation
   - Notification dispatch
   - Resource cleanup

### Workflow Types

**Truck Breakdown Workflow**
- Validate breakdown information
- Create maintenance event
- Find replacement resources
- Reassign affected loads
- Obtain maintenance approval
- Notify stakeholders

**Driver Reassignment Workflow**
- Validate driver unavailability
- Identify affected assignments
- Find replacement drivers
- Optimize new assignments
- Obtain approval
- Execute reassignments

**Delay Handling Workflow**
- Analyze delay impact
- Assess customer impact
- Optimize recovery plan
- Customer notification
- Schedule updates

### Orchestration Layer

**Workflow Engine** (`app/orchestration/workflow_engine.py`)
- State machine-based workflow orchestration
- Automated recovery from operational exceptions
- Integration with optimization engine for decision support
- Event-driven workflow triggers

**Key Workflows** (`app/orchestration/workflows.py`)
- **Truck Breakdown Recovery**: Automatic reassignment and maintenance coordination
- **Driver Reassignment**: Coverage for unavailable drivers
- **Delay Handling**: Customer notification and recovery planning

### Human Approval Workflow

**Approval System** (`app/api/routes/approvals.py`)
- Configurable approval gates for critical decisions
- Role-based approval routing and escalation
- Audit trail for all approval decisions
- Integration with workflow engine for automated triggers

**Approval Types**
- Maintenance approvals
- Driver reassignments
- Schedule changes
- Exception handling plans

## Operational State Management

### State Architecture

The operational state engine maintains a unified view of fleet operations:

1. **State Models**
   - Immutable state objects
   - Event-sourced state updates
   - Conflict resolution strategies

2. **State Persistence**
   - Redis for hot state (fast access)
   - PostgreSQL for cold state (durability)
   - Event log for state reconstruction

3. **State Consistency**
   - Distributed locking for critical updates
   - Conflict detection and resolution
   - Audit trail for all state changes

### State Synchronization

```mermaid
graph TB
    subgraph "State Synchronization"
        A[Event Bus] --> B[State Engine]
        B --> C[Redis Cache]
        B --> D[PostgreSQL]
        C --> E[State Queries]
        D --> F[Audit & Analytics]
        B --> G[Change Notifications]
        G --> H[Optimization Engine]
    end
```

## Scalability Considerations

### Horizontal Scalability

1. **Event Bus Scaling**
   - Redis cluster for high availability
   - Partitioned event streams by tenant
   - Consumer group scaling

2. **State Engine Scaling**
   - Redis clustering for state cache
   - Database sharding for large fleets
   - Read replicas for query scaling

3. **Optimization Engine Scaling**
   - Parallel optimization algorithms
   - Distributed constraint solving
   - Resource pool management

### Performance Optimization

1. **Caching Strategy**
   - Multi-level caching (Redis + application)
   - Intelligent cache invalidation
   - Precomputed optimization results

2. **Database Optimization**
   - Indexing strategy for state queries
   - Partitioning for time-series data
   - Connection pooling and query optimization

3. **Resource Management**
   - Async processing throughout
   - Connection pooling for external APIs
   - Rate limiting and backpressure handling

## Tenant Isolation

### Multi-Tenancy Strategy

1. **Data Isolation**
   - Tenant-scoped database schemas
   - Redis namespace isolation
   - Event stream partitioning

2. **Resource Isolation**
   - Per-tenant resource pools
   - Rate limiting per tenant
   - Independent optimization contexts

3. **Security Isolation**
   - Tenant-specific authentication
   - API key isolation
   - Audit trail separation

### Tenant Context

All system components operate with tenant context:
- Event bus: `tenant_id` routing key
- State engine: Tenant-scoped state keys
- Optimization: Tenant-specific constraints
- Workflows: Tenant isolation throughout

## Technology Stack

### Core Technologies
- **Event Bus**: Redis Streams
- **State Cache**: Redis
- **Database**: PostgreSQL
- **API Framework**: FastAPI
- **Async Runtime**: asyncio

### Integration Technologies
- **External APIs**: HTTP/REST clients
- **Data Processing**: Python async/await
- **Serialization**: JSON with Pydantic models

### Monitoring & Observability
- **Logging**: Structured logging with tenant context
- **Metrics**: Performance and business metrics
- **Health Checks**: Component health monitoring

## Deployment Architecture

### Container Strategy
- Microservice deployment with Docker
- Kubernetes orchestration for scaling
- Service mesh for inter-service communication

### Data Persistence
- Redis cluster for state and events
- PostgreSQL with read replicas
- Backup and disaster recovery procedures

### External Dependencies
- Makalu TMS API integration
- Samsara ELD API integration
- Configurable rate limiting and retry logic

This architecture provides a robust, scalable foundation for AI-powered fleet optimization with real-time responsiveness and human oversight capabilities.
