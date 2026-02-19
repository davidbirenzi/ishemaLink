# IshemaLink System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Mobile[Mobile App]
        Web[Web Dashboard]
    end
    
    subgraph "Load Balancer"
        Nginx[Nginx Reverse Proxy]
    end
    
    subgraph "Application Layer"
        Web1[Django Web Server 1]
        Web2[Django Web Server 2]
        Web3[Django Web Server 3]
        Worker1[Celery Worker 1]
        Worker2[Celery Worker 2]
    end
    
    subgraph "Data Layer"
        DB[(PostgreSQL)]
        Redis[(Redis Cache)]
    end
    
    subgraph "External Services"
        MTN[MTN Mobile Money]
        Airtel[Airtel Money]
        RRA[RRA EBM System]
        RURA[RURA Transport Auth]
    end
    
    Mobile --> Nginx
    Web --> Nginx
    Nginx --> Web1
    Nginx --> Web2
    Nginx --> Web3
    
    Web1 --> DB
    Web2 --> DB
    Web3 --> DB
    
    Web1 --> Redis
    Web2 --> Redis
    Web3 --> Redis
    
    Worker1 --> Redis
    Worker2 --> Redis
    Worker1 --> DB
    Worker2 --> DB
    
    Web1 --> MTN
    Web1 --> Airtel
    Web1 --> RRA
    Web1 --> RURA
```

## Booking Flow

```mermaid
sequenceDiagram
    participant Agent
    participant API
    participant BookingService
    participant PaymentService
    participant MoMo
    participant RRA
    participant RURA
    participant Driver
    
    Agent->>API: Create Shipment
    API->>BookingService: Calculate Tariff
    BookingService-->>API: Shipment Created (PENDING)
    API-->>Agent: Shipment Details + Tariff
    
    Agent->>API: Initiate Payment
    API->>PaymentService: Request Payment
    PaymentService->>MoMo: Push Payment Request
    MoMo-->>Agent: Payment Prompt
    Agent->>MoMo: Confirm Payment
    
    MoMo->>API: Webhook (Payment Success)
    API->>RRA: Request EBM Signature
    RRA-->>API: Digital Signature
    
    API->>RURA: Verify Driver License
    RURA-->>API: License Valid
    
    API->>BookingService: Assign Driver
    BookingService->>Driver: Notify Assignment
    BookingService-->>API: Shipment ASSIGNED
    API-->>Agent: Confirmation + Tracking Code
```

## Data Flow

```mermaid
flowchart LR
    A[Agent Creates Shipment] --> B{Calculate Tariff}
    B --> C[Store in PostgreSQL]
    C --> D[Initiate Payment]
    D --> E{Payment Success?}
    E -->|Yes| F[Get EBM Signature]
    E -->|No| G[Cancel Shipment]
    F --> H[Verify Driver License]
    H --> I[Assign Driver]
    I --> J[Send Notifications]
    J --> K[Update Cache]
    K --> L[Track in Real-time]
```

## Component Responsibilities

### Web Servers (Django)
- Handle HTTP/HTTPS requests
- Business logic execution
- API endpoint serving
- WebSocket connections for tracking

### Celery Workers
- Async task processing
- SMS/Email notifications
- Background data processing
- Scheduled jobs

### PostgreSQL
- Primary data store
- ACID-compliant transactions
- Shipment records
- User data
- Payment history

### Redis
- Session storage
- Cache layer
- Celery message broker
- WebSocket channel layer

### Nginx
- SSL/TLS termination
- Load balancing
- Static file serving
- WebSocket proxy

## Security Architecture

```mermaid
graph TB
    Internet[Internet] --> Firewall[Firewall<br/>Ports 80, 443]
    Firewall --> Nginx[Nginx<br/>SSL/TLS]
    Nginx --> Auth[Authentication Layer]
    Auth --> RBAC[Role-Based Access Control]
    RBAC --> API[API Endpoints]
    API --> DB[(Encrypted Database)]
```

## Deployment Architecture (Rwanda Data Center)

```mermaid
graph TB
    subgraph "Rwanda Data Center - AOS/KtRN"
        LB[Load Balancer]
        
        subgraph "Application Cluster"
            App1[App Server 1]
            App2[App Server 2]
            App3[App Server 3]
        end
        
        subgraph "Database Cluster"
            DBMaster[(Primary DB)]
            DBReplica[(Replica DB)]
        end
        
        subgraph "Cache Cluster"
            Redis1[Redis Master]
            Redis2[Redis Replica]
        end
        
        Backup[Backup Storage]
    end
    
    LB --> App1
    LB --> App2
    LB --> App3
    
    App1 --> DBMaster
    App2 --> DBMaster
    App3 --> DBMaster
    
    DBMaster --> DBReplica
    DBMaster --> Backup
    
    App1 --> Redis1
    Redis1 --> Redis2
```

## Scalability Strategy

- **Horizontal Scaling**: Add more web/worker containers
- **Database**: Read replicas for analytics queries
- **Caching**: Redis cluster for distributed cache
- **CDN**: Static assets via local CDN
- **Queue**: Celery for async processing

## High Availability

- **Web Tier**: Multiple instances behind load balancer
- **Database**: Primary-replica setup with automatic failover
- **Cache**: Redis Sentinel for HA
- **Monitoring**: Health checks every 10 seconds
- **Auto-restart**: Docker restart policies
