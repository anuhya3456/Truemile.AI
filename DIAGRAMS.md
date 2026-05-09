# TrueMile Fleet Optimization System - Architecture Diagrams

## System Overview

```mermaid
graph TB
    subgraph "External Systems"
        A[Samsara ELD API]
        B[Makalu TMS API]
        C[Customer Portal]
        D[Mobile Driver App]
    end
    
    subgraph "API Gateway"
        E[FastAPI Application]
        F[Middleware Layer]
        G[Authentication]
    end
    
    subgraph "Core Services"
        H[Event Bus]
        I[Optimization Engine]
        J[Workflow Engine]
        K[State Management]
    end
    
    subgraph "Data Layer"
        L[PostgreSQL]
        M[Redis Cache]
        N[Alembic Migrations]
    end
    
    subgraph "Infrastructure"
        O[Docker Containers]
        P[Monitoring Stack]
        Q[Logging System]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    
    H --> L
    I --> L
    J --> L
    K --> M
    
    K --> L
    
    E --> O
    O --> P
    O --> Q
```

## Event-Driven Architecture

```mermaid
sequenceDiagram
    participant E as External System
    participant API as API Layer
    participant EB as Event Bus
    participant EH as Event Handler
    participant W as Workflow Engine
    participant O as Optimization Engine
    participant DB as Database
    
    E->>API: Trigger Event
    API->>EB: Publish Event
    EB->>EH: Route to Handler
    EH->>DB: Update State
    EH->>W: Trigger Workflow
    
    W->>O: Request Optimization
    O->>DB: Load Data
    O->>O: Calculate Optimization
    O->>W: Return Recommendations
    W->>DB: Update Workflow State
    W->>EB: Emit Result Event
    EB->>API: Notify Completion
    API->>E: Return Response
```

## Optimization Pipeline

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
    
    subgraph "Scoring Factors"
        J[Revenue per Mile]
        K[Deadhead Miles]
        L[HOS Compliance]
        M[Driver Preferences]
        N[Equipment Utilization]
        O[Schedule Continuity]
    end
    
    E --> J
    E --> K
    E --> L
    E --> M
    E --> N
    E --> O
```

## Workflow Execution Model

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Running: Start
    Running --> Completed: Success
    Running --> Failed: Error
    Running --> Paused: Manual Step
    Paused --> Running: Resume
    Failed --> Pending: Retry
    Completed --> [*]
    
    note right of Running
        Execute steps in order
        Handle dependencies
        Manage parallel execution
        Track human approvals
    end note
```

## Database Schema

```mermaid
erDiagram
    Fleet ||--o{ Terminal : has
    Fleet ||--o{ Truck : owns
    Fleet ||--o{ Driver : employs
    Fleet ||--o{ Load : manages
    
    Terminal ||--o{ Truck : home_base
    Terminal ||--o{ Driver : home_base
    Terminal ||--o{ Load : origin
    Terminal ||--o{ Load : destination
    
    Truck ||--o{ Assignment : assigned
    Driver ||--o{ Assignment : assigned
    Load ||--o{ Assignment : contains
    
    Assignment ||--o{ AssignmentEvent : generates
    Driver ||--o{ HOSLog : records
    
    Event ||--o{ Workflow : triggers
    Workflow ||--o{ WorkflowStep : contains
    Workflow ||--o{ Approval : requires
    
    Event ||--o{ OptimizationRun : triggers
```

## Multi-Tenant Architecture

```mermaid
graph TD
    A[HTTP Request] --> B[Tenant Middleware]
    B --> C[Tenant Validation]
    C --> D[Database Query]
    D --> E[Tenant Filter]
    E --> F[Response]
    
    B --> G[Invalid Tenant]
    G --> H[403 Forbidden]
```

## API Request Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API Gateway
    participant M as Middleware
    participant S as Service
    participant D as Database
    participant C2 as Cache
    
    C->>G: HTTP Request
    G->>M: Forward Request
    M->>M: Tenant Isolation
    M->>M: Authentication
    M->>S: Call Service
    S->>C2: Check Cache
    alt Cache Hit
        C2->>S: Return Cached Data
    else Cache Miss
        S->>D: Query Database
        D->>S: Return Data
        S->>C2: Update Cache
    end
    S->>M: Return Response
    M->>G: Forward Response
    G->>C: HTTP Response
```

## Integration Patterns

```mermaid
graph LR
    subgraph "TrueMile System"
        A[Integration Client]
        B[Data Transformer]
        C[Error Handler]
        D[Cache Layer]
    end
    
    subgraph "External API"
        E[REST Endpoint]
        F[Authentication]
        G[Rate Limiting]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> E
```

## Scaling Architecture

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx Load Balancer]
    end
    
    subgraph "Application Servers"
        API1[FastAPI Instance 1]
        API2[FastAPI Instance 2]
        API3[FastAPI Instance N]
    end
    
    subgraph "Data Layer"
        DB[PostgreSQL Primary]
        REPL[PostgreSQL Replicas]
        REDIS[Redis Cluster]
    end
    
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> DB
    API2 --> DB
    API3 --> DB
    
    API1 --> REPL
    API2 --> REPL
    API3 --> REPL
    
    API1 --> REDIS
    API2 --> REDIS
    API3 --> REDIS
```

## Error Handling Flow

```mermaid
graph TD
    A[Request] --> B[Service Layer]
    B --> C{Error?}
    C -->|No| D[Success Response]
    C -->|Yes| E[Error Handler]
    E --> F{Retryable?}
    F -->|Yes| G[Retry Logic]
    F -->|No| H[Error Response]
    G --> I{Max Retries?}
    I -->|No| B
    I -->|Yes| H
```

## Monitoring Stack

```mermaid
graph LR
    subgraph "Application"
        A[FastAPI App]
        B[Custom Metrics]
    end
    
    subgraph "Monitoring"
        C[Prometheus]
        D[Grafana]
        E[AlertManager]
    end
    
    subgraph "Logging"
        F[Structured Logs]
        G[Log Aggregation]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    A --> F
    F --> G
```

## Health Check Architecture

```mermaid
graph TD
    A[Health Check] --> B[Database Connection]
    A --> C[Redis Connection]
    A --> D[Event Bus Status]
    A --> E[Optimization Engine]
    
    B --> F{Healthy?}
    C --> G{Healthy?}
    D --> H{Healthy?}
    E --> I{Healthy?}
    
    F -->|Yes| J[Component OK]
    F -->|No| K[Component Error]
    
    G -->|Yes| J
    G -->|No| K
    
    H -->|Yes| J
    H -->|No| K
    
    I -->|Yes| J
    I -->|No| K
    
    J --> L[Overall Healthy]
    K --> M[Overall Unhealthy]
```

## Caching Strategy

```mermaid
graph LR
    A[Request] --> B{Cache Check}
    B -->|Hit| C[Return Cached]
    B -->|Miss| D[Database Query]
    D --> E[Update Cache]
    E --> F[Return Data]
    
    subgraph "Cache Layers"
        G[Application Cache]
        H[Redis Cache]
        I[Database Query Cache]
    end
    
    C --> G
    E --> H
    D --> I
```

## Deployment Architecture

### Development Environment

```mermaid
graph TB
    subgraph "Development"
        A[Developer Machine]
        B[Docker Compose]
        C[PostgreSQL Container]
        D[Redis Container]
        E[FastAPI Container]
        F[Nginx Container]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
```

### Production Environment

```mermaid
graph TB
    subgraph "Production"
        A[Load Balancer]
        B[API Servers]
        C[PostgreSQL Primary]
        D[PostgreSQL Replicas]
        E[Redis Cluster]
        F[Kafka Cluster]
        G[Monitoring Stack]
        H[Logging Stack]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    G --> B
    H --> B
```

## Security Architecture

```mermaid
graph TD
    A[HTTP Request] --> B[Rate Limiting]
    B --> C[Authentication]
    C --> D[Authorization]
    D --> E[Input Validation]
    E --> F[Business Logic]
    F --> G[Response]
    
    subgraph "Security Layers"
        H[WAF Rules]
        I[JWT Validation]
        J[RBAC Checks]
        K[SQL Injection Prevention]
    end
    
    B --> H
    C --> I
    D --> J
    E --> K
```

## Performance Optimization

```mermaid
graph TD
    A[Request] --> B[Load Balancer]
    B --> C[API Instance]
    C --> D[Cache Layer]
    D --> E{Cache Hit?}
    E -->|Yes| F[Return Response]
    E -->|No| G[Database Query]
    G --> H[Update Cache]
    H --> I[Return Response]
    
    subgraph "Optimization Techniques"
        J[Connection Pooling]
        K[Query Optimization]
        L[Indexing Strategy]
        M[Async Processing]
    end
    
    G --> J
    G --> K
    G --> L
    C --> M
```

## Data Flow for Truck Breakdown

```mermaid
sequenceDiagram
    participant T as Truck
    participant ELD as ELD System
    participant API as TrueMile API
    participant EB as Event Bus
    participant WE as Workflow Engine
    participant OE as Optimization Engine
    participant H as Human Approver
    
    T->>ELD: Breakdown Detected
    ELD->>API: Breakdown Event
    API->>EB: Publish Event
    EB->>WE: Trigger Workflow
    WE->>OE: Request Reassignment
    OE->>WE: Return Options
    WE->>H: Approval Request
    H->>WE: Approval Decision
    WE->>API: Update Assignment
    API->>ELD: New Assignment
```

## Driver Assignment Optimization

```mermaid
graph TD
    A[New Load] --> B[Available Drivers]
    B --> C[Constraint Filtering]
    C --> D[HOS Compliance Check]
    D --> E[Equipment Compatibility]
    E --> F[Location Proximity]
    F --> G[Scoring Algorithm]
    G --> H[Ranked Candidates]
    H --> I[Human Review]
    I --> J[Final Assignment]
    
    subgraph "Scoring Factors"
        K[Revenue per Mile]
        L[Deadhead Distance]
        M[Driver Preference]
        N[Schedule Continuity]
        O[Equipment Utilization]
    end
    
    G --> K
    G --> L
    G --> M
    G --> N
    G --> O
```

## Real-time Event Processing

```mermaid
graph LR
    subgraph "Event Sources"
        A[ELD Telemetry]
        B[TMS Updates]
        C[Mobile Apps]
        D[External APIs]
    end
    
    subgraph "Event Processing"
        E[Event Ingestion]
        F[Event Validation]
        G[Event Routing]
        H[Event Processing]
    end
    
    subgraph "Event Consumers"
        I[Workflow Engine]
        J[Optimization Engine]
        K[State Management]
        L[Notification Service]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
    H --> L
```

## Microservices Evolution Path

```mermaid
graph TB
    subgraph "Current: Modular Monolith"
        A[FastAPI Application]
        B[Shared Database]
        C[Internal Services]
    end
    
    subgraph "Phase 1: Service Extraction"
        D[Optimization Service]
        E[Workflow Service]
        F[Integration Service]
        G[Shared Database]
    end
    
    subgraph "Phase 2: Full Microservices"
        H[API Gateway]
        I[Optimization Service]
        J[Workflow Service]
        K[Integration Service]
        L[User Service]
        M[Dedicated Databases]
        N[Event Bus]
    end
    
    A --> D
    A --> E
    A --> F
    
    D --> G
    E --> G
    F --> G
    
    H --> I
    H --> J
    H --> K
    H --> L
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    I --> N
    J --> N
    K --> N
    L --> N
```

## Technology Stack Overview

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[React Dashboard]
        B[Mobile App]
        C[Customer Portal]
    end
    
    subgraph "API Layer"
        D[FastAPI]
        E[Pydantic]
        F[Middleware]
    end
    
    subgraph "Business Logic"
        G[Optimization Engine]
        H[Workflow Engine]
        I[Event System]
    end
    
    subgraph "Data Layer"
        J[PostgreSQL]
        K[Redis]
        L[Alembic]
    end
    
    subgraph "Infrastructure"
        M[Docker]
        N[Nginx]
        O[Prometheus]
        P[Grafana]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> G
    D --> H
    D --> I
    
    G --> J
    H --> J
    I --> J
    
    G --> K
    H --> K
    I --> K
    
    J --> L
    
    D --> M
    M --> N
    M --> O
    M --> P
```

## Compliance and Security Flow

```mermaid
graph TD
    A[Request] --> B[Tenant Validation]
    B --> C[Authentication Check]
    C --> D[Authorization Verification]
    D --> E[Input Sanitization]
    E --> F[Business Logic]
    F --> G[Audit Logging]
    G --> H[Response]
    
    subgraph "Security Controls"
        I[Rate Limiting]
        J[Input Validation]
        K[SQL Injection Prevention]
        L[XSS Protection]
    end
    
    subgraph "Compliance Features"
        M[Audit Trails]
        N[Data Encryption]
        O[Access Controls]
        P[Retention Policies]
    end
    
    B --> I
    E --> J
    F --> K
    F --> L
    
    G --> M
    G --> N
    G --> O
    G --> P
```

## Disaster Recovery Architecture

```mermaid
graph TB
    subgraph "Primary Region"
        A[Load Balancer]
        B[API Servers]
        C[Primary Database]
        D[Redis Cluster]
    end
    
    subgraph "Backup Region"
        E[Standby Load Balancer]
        F[Standby API Servers]
        G[Replica Database]
        H[Backup Redis]
    end
    
    subgraph "Recovery Process"
        I[Health Monitoring]
        J[Failover Detection]
        K[Traffic Routing]
        L[Data Sync]
    end
    
    A --> B
    B --> C
    B --> D
    
    E --> F
    F --> G
    F --> H
    
    C --> G
    D --> H
    
    I --> J
    J --> K
    K --> L
```

## Performance Monitoring Dashboard

```mermaid
graph TB
    subgraph "Metrics Collection"
        A[Application Metrics]
        B[Infrastructure Metrics]
        C[Business Metrics]
        D[Custom Metrics]
    end
    
    subgraph "Monitoring Stack"
        E[Prometheus]
        F[Grafana]
        G[AlertManager]
    end
    
    subgraph "Dashboard Views"
        H[System Overview]
        I[Performance Metrics]
        J[Error Rates]
        K[Business KPIs]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    
    F --> H
    F --> I
    F --> J
    F --> K
```
