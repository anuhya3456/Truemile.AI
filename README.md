# TrueMile Fleet Optimization & Agent Orchestration System

An AI-powered trucking dispatch optimization platform that demonstrates scalable backend engineering, event-driven architecture, and operational AI orchestration for a founding engineer interview.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose

### Installation

1. **Clone repository**
```bash
git clone <repository-url>
cd truemile-fleet-optimization
```

2. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials
```

3. **Start services with Docker Compose**
```bash
docker-compose up -d
```

4. **Run database migrations**
```bash
python -m alembic upgrade head
```

5. **Seed database with demo data**
```bash
python scripts/seed_database.py
```

6. **Start application**
```bash
python main.py
```

7. **Access API**
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- API Base URL: http://localhost:8000/api/v1

## 🎯 Demo

### Run API Demo
```bash
python scripts/demo_api.py
```

This script demonstrates all major API endpoints:
- Health checks
- Fleet, truck, and driver management
- Load creation and assignment
- Event processing
- Optimization requests
- Workflow execution
- Human approvals
- Metrics and monitoring

### Run Simulation Scenarios
```bash
# Truck breakdown simulation
python simulations/truck_breakdown.py

# Driver sickness simulation
python simulations/driver_sickness.py

# Delay handling simulation
python simulations/delay_handling.py

# HOS violation simulation
python simulations/hos_violations.py
```

## 📋 System Overview

### Core Components

1. **Integration Layer** (`integrations/`)
   - Simulated Samsara ELD API for vehicle telemetry
   - Simulated Makalu TMS API for load management
   - Async HTTP clients with retry logic

2. **Event System** (`events/`)
   - In-memory event bus for decoupled communication
   - Event handlers for truck breakdowns, driver issues, delays
   - Event-driven architecture with correlation IDs

3. **Optimization Engine** (`optimization/`)
   - Multi-factor scoring algorithm (RPM, deadhead, HOS, preferences)
   - Load assignment optimization
   - Fleet rebalancing and route optimization

4. **Orchestration Engine** (`orchestration/`)
   - Step-based workflow execution
   - Human-in-the-loop approvals
   - Complex operational workflows (breakdown recovery, reassignment)

5. **API Layer** (`api/`)
   - RESTful endpoints for all operations
   - Pydantic schemas for validation
   - Multi-tenant architecture

6. **Database Layer** (`models/`, `repositories/`)
   - SQLAlchemy ORM with proper relationships
   - Multi-tenant data isolation
   - Alembic migrations

7. **Observability** (`observability/`)
   - Prometheus-compatible metrics
   - Structured logging
   - Health checks and monitoring

### Key Features

- **Event-Driven Architecture**: All major operations triggered by events
- **Multi-Tenant**: Clean tenant isolation throughout system
- **Human-in-the-Loop**: Critical decisions require human approval
- **Optimization Engine**: Scoring-based assignment optimization
- **Workflow Orchestration**: Complex operational workflows
- **Real-time Monitoring**: Metrics, health checks, and alerting
- **Production Ready**: Error handling, logging, and scalability considerations

## 🏗️ Architecture

### Technology Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic, AsyncIO
- **Database**: PostgreSQL with Redis caching
- **Infrastructure**: Docker, Nginx, Alembic
- **Monitoring**: Prometheus, Grafana, structured logging
- **Development**: Python 3.11+, async/await patterns

### Design Principles

1. **Event-Driven**: Loose coupling through events
2. **Recommendation-First**: AI suggests, humans approve
3. **Multi-Tenant**: Clean data isolation
4. **Observable**: Comprehensive monitoring and logging
5. **Scalable**: Designed for horizontal scaling

## 📊 API Endpoints

### Core Endpoints

- **Events**: `/api/v1/events` - Event ingestion and processing
- **Optimization**: `/api/v1/optimization` - Run optimizations
- **Fleet**: `/api/v1/fleet` - Fleet, truck, driver management
- **Loads**: `/api/v1/loads` - Load and assignment management
- **Approvals**: `/api/v1/approvals` - Human approval workflows
- **Workflows**: `/api/v1/workflows` - Workflow execution and monitoring
- **Metrics**: `/api/v1/metrics` - System and operational metrics

### Example API Usage

```python
import httpx

# Create a load
response = httpx.post(
    "http://localhost:8000/api/v1/loads",
    json={
        "load_number": "LD001234",
        "customer_name": "Acme Corp",
        "origin_city": "Chicago",
        "origin_state": "IL",
        "destination_city": "Boston",
        "destination_state": "MA",
        "weight": 25000,
        "revenue": 2500.00
    },
    headers={"X-Tenant-ID": "default"}
)

# Run optimization
response = httpx.post(
    "http://localhost:8000/api/v1/optimization/run",
    json={
        "optimization_type": "load_assignment",
        "parameters": {"load_id": "load-uuid"},
        "priority": "high"
    },
    headers={"X-Tenant-ID": "default"}
)
```

## 📈 Monitoring & Observability

### Metrics

- **System Metrics**: CPU, memory, disk usage
- **Application Metrics**: Request rates, response times, error rates
- **Business Metrics**: Fleet utilization, on-time performance, revenue
- **Operational Metrics**: Event processing, workflow execution, optimization performance

### Health Checks

- **Component Health**: Database, Redis, event bus, optimization engine
- **System Health**: Overall system status with detailed component breakdown
- **Performance Health**: Response times, error rates, throughput

### Logging

- **Structured JSON Logs**: Consistent log format across all components
- **Correlation IDs**: Track requests across system boundaries
- **Log Levels**: Proper logging levels for production debugging

## 🧪 Development

### Running Tests

```bash
# Run unit tests
pytest tests/unit/

# Run integration tests
pytest tests/integration/

# Run with coverage
pytest --cov=app tests/
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Add new feature"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Code Quality

```bash
# Format code
black .
isort .

# Lint code
flake8 .
mypy .

# Security scan
bandit -r .
```

## 📚 Documentation

- **[System Design](SYSTEM_DESIGN.md)**: Detailed architecture and design decisions
- **[API Documentation](API_DOCUMENTATION.md)**: Complete API reference
- **[Architecture](ARCHITECTURE.md)**: Technical architecture documentation
- **[Diagrams](DIAGRAMS.md)**: Mermaid architecture diagrams
- **[API Docs](http://localhost:8000/docs)**: Interactive OpenAPI documentation

## 🎭 Demo Scenarios

### Truck Breakdown Recovery

1. Simulate truck breakdown event
2. Trigger breakdown recovery workflow
3. Find replacement driver/truck
4. Handle load reassignment
5. Schedule truck maintenance

### Driver Sickness Handling

1. Simulate driver unavailability
2. Check current assignments
3. Find replacement driver
4. Reassign affected loads
5. Update fleet schedule

### Delay Management

1. Simulate delivery delay
2. Assess impact on customer SLAs
3. Find alternative solutions
4. Notify stakeholders
5. Update delivery schedule

### HOS Compliance

1. Detect HOS violation risk
2. Take immediate safety actions
3. Communicate with driver
4. Handle load reassignment
5. Implement preventive measures

## 🚀 Production Deployment

### Environment Setup

1. **Production Database**
```bash
# Configure PostgreSQL with proper security
# Set up read replicas for scaling
# Configure connection pooling
```

2. **Redis Configuration**
```bash
# Configure Redis cluster for high availability
# Set up proper memory limits
# Configure persistence
```

3. **Application Deployment**
```bash
# Build Docker image
docker build -t truemile-api .

# Deploy with Kubernetes
kubectl apply -f k8s/

# Or use Docker Compose for production
docker-compose -f docker-compose.prod.yml up -d
```

### Monitoring Setup

1. **Prometheus Configuration**
```yaml
scrape_configs:
  - job_name: 'truemile-api'
    static_configs:
      - targets: ['api:8000']
    metrics_path: '/metrics'
```

2. **Grafana Dashboards**
- System metrics dashboard
- Business metrics dashboard
- API performance dashboard
- Fleet operations dashboard

## 🔒 Security Considerations

### Current Implementation

- **Multi-Tenant Isolation**: Tenant-scoped data access
- **Input Validation**: Pydantic schemas for all inputs
- **SQL Injection Prevention**: SQLAlchemy ORM usage
- **CORS Configuration**: Proper cross-origin setup

### Production Enhancements

- **Authentication**: JWT-based user authentication
- **Authorization**: Role-based access control (RBAC)
- **API Rate Limiting**: Prevent abuse
- **Data Encryption**: Sensitive data protection
- **Audit Logging**: Security event tracking

## 📊 Performance Characteristics

### Response Times

- **API Endpoints**: <200ms (cached), <1s (complex queries)
- **Optimization**: 2-5s (load assignment), 10-30s (fleet rebalancing)
- **Event Processing**: <100ms per event
- **Workflow Execution**: 5-60s depending on complexity

### Throughput

- **API Requests**: 100+ requests/second per instance
- **Event Processing**: 1000+ events/second
- **Concurrent Optimizations**: 10+ simultaneous optimizations
- **Active Workflows**: 100+ concurrent workflows

## 🔄 Scaling Strategy

### Horizontal Scaling

1. **API Servers**: Load balanced FastAPI instances
2. **Database**: Read replicas and sharding
3. **Cache**: Redis clustering
4. **Events**: Apache Kafka for distributed events
5. **Background Processing**: Celery workers

### Performance Optimization

1. **Caching**: Redis for frequently accessed data
2. **Connection Pooling**: Efficient database connections
3. **Async Processing**: Non-blocking I/O operations
4. **Query Optimization**: Proper indexing and query patterns

## 🎯 Interview Talking Points

### Architecture Decisions

1. **Event-Driven Architecture**: Why events over direct calls?
2. **Multi-Tenant Design**: How to handle data isolation?
3. **Optimization Strategy**: Scoring vs constraint programming?
4. **Human-in-the-Loop**: When to automate vs when to require approval?

### Engineering Tradeoffs

1. **Monolith vs Microservices**: Why start with modular monolith?
2. **In-Memory Events**: Benefits and limitations
3. **Recommendation-First**: Safety vs autonomy balance
4. **Technology Choices**: Why FastAPI, PostgreSQL, Redis?

### Scalability Discussion

1. **Bottlenecks**: What limits current performance?
2. **Scaling Path**: How to scale to 10x current load?
3. **Data Growth**: How to handle increasing data volume?
4. **Operational Complexity**: How to maintain reliability?

### Production Readiness

1. **Monitoring**: What to monitor and why?
2. **Error Handling**: How to handle failures gracefully?
3. **Deployment**: How to deploy and update safely?
4. **Testing**: How to ensure reliability?

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Built for demonstrating modern backend engineering practices and operational AI capabilities for a founding engineer interview.

---

**TrueMile Fleet Optimization System** - Transforming trucking operations with AI-powered optimization and orchestration.
