# IshemaLink Scalability Plan: 50,000 Users by 2025

## Current State (Pilot Phase)
- **Users**: ~500 agents, 100 drivers
- **Daily Shipments**: ~200
- **Peak Load**: 50 concurrent users
- **Infrastructure**: Single server, basic setup

## Target State (National Rollout)
- **Users**: 50,000 agents, 5,000 drivers
- **Daily Shipments**: 20,000+
- **Peak Load**: 5,000+ concurrent users (harvest season)
- **Infrastructure**: Distributed, highly available

## Scaling Dimensions

### 1. Application Tier Scaling

**Current**: 1 web server (4 Gunicorn workers)

**Year 1 (5,000 users)**:
- 3 web servers
- 4 workers each = 12 total workers
- Load balancer distributes traffic
- Estimated capacity: 1,200 concurrent users

**Year 2 (50,000 users)**:
- 10 web servers
- 8 workers each = 80 total workers
- Auto-scaling based on CPU/memory
- Estimated capacity: 8,000 concurrent users

**Implementation**:
```yaml
# docker-compose.scale.yml
services:
  web:
    deploy:
      replicas: 10
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

**Cost Estimate**:
- Year 1: 3 servers × $200/month = $600/month
- Year 2: 10 servers × $200/month = $2,000/month

### 2. Database Scaling

**Current**: Single PostgreSQL instance

**Year 1**:
- Primary-Replica setup
- Read queries → Replica
- Write queries → Primary
- Automated failover

**Year 2**:
- 1 Primary + 3 Read Replicas
- Connection pooling (PgBouncer)
- Partitioning by date (shipments table)
- Archive old data (> 1 year) to cold storage

**Implementation**:
```python
# settings.py
DATABASES = {
    'default': {  # Write operations
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'db-primary.ishemalink.rw',
    },
    'replica': {  # Read operations
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'db-replica.ishemalink.rw',
    }
}

DATABASE_ROUTERS = ['core.routers.ReadReplicaRouter']
```

**Performance Targets**:
- Query response time: < 100ms (p95)
- Write throughput: 1,000 TPS
- Read throughput: 10,000 TPS

**Cost Estimate**:
- Year 1: Primary + Replica = $400/month
- Year 2: Primary + 3 Replicas = $800/month

### 3. Cache Layer Scaling

**Current**: Single Redis instance

**Year 1**:
- Redis Sentinel (HA)
- 1 Master + 2 Replicas
- Automatic failover

**Year 2**:
- Redis Cluster (sharding)
- 6 nodes (3 masters, 3 replicas)
- Distributed cache across nodes

**Caching Strategy**:
```python
# Cache hot data
- Driver availability: 30 seconds TTL
- Dashboard stats: 5 minutes TTL
- Route distances: 1 hour TTL
- User sessions: 24 hours TTL
```

**Cost Estimate**:
- Year 1: $150/month
- Year 2: $400/month

### 4. Async Task Processing

**Current**: 1 Celery worker

**Year 1**:
- 3 Celery workers
- Separate queues for priority tasks
- Rate limiting on SMS/Email

**Year 2**:
- 10 Celery workers
- Queue priorities:
  - Critical: Payment processing
  - High: Notifications
  - Normal: Analytics
  - Low: Reporting

**Implementation**:
```python
# celery.py
app.conf.task_routes = {
    'apps.payments.*': {'queue': 'critical'},
    'apps.notifications.*': {'queue': 'high'},
    'apps.analytics.*': {'queue': 'normal'},
}
```

### 5. Real-time Tracking Scaling

**Current**: WebSocket via Channels + Redis

**Year 1**:
- Channels with Redis backend
- 1,000 concurrent WebSocket connections

**Year 2**:
- Channels with Redis Cluster
- 10,000 concurrent WebSocket connections
- Fallback to polling for older devices

**Optimization**:
- Location updates batched (every 30 seconds)
- Only active shipments tracked
- Automatic disconnect after delivery

### 6. File Storage Scaling

**Current**: Local file storage

**Year 1**:
- Rwanda-based S3-compatible storage (MinIO)
- CDN for static assets

**Year 2**:
- Distributed object storage
- Image optimization (compress uploads)
- Lazy loading for documents

### 7. Network & CDN

**Year 1**:
- Local CDN for static assets
- Gzip compression enabled
- HTTP/2 support

**Year 2**:
- Multi-region CDN (within Rwanda)
- Edge caching for API responses
- WebP image format

## Monitoring & Observability

### Metrics to Track

**Application Metrics**:
- Request rate (requests/second)
- Response time (p50, p95, p99)
- Error rate (%)
- Active users (concurrent)

**Infrastructure Metrics**:
- CPU usage (%)
- Memory usage (%)
- Disk I/O (IOPS)
- Network throughput (Mbps)

**Business Metrics**:
- Shipments created/hour
- Payment success rate (%)
- Average delivery time (hours)
- Driver utilization (%)

### Alerting Thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| CPU Usage | 70% | 85% |
| Memory Usage | 75% | 90% |
| Response Time | 500ms | 1000ms |
| Error Rate | 1% | 5% |
| Disk Space | 80% | 90% |

### Tools

- **Prometheus**: Metrics collection
- **Grafana**: Visualization dashboards
- **Sentry**: Error tracking
- **ELK Stack**: Log aggregation

## Database Optimization

### Indexing Strategy

```sql
-- High-traffic queries
CREATE INDEX idx_shipment_status ON shipments(status);
CREATE INDEX idx_shipment_tracking ON shipments(tracking_code);
CREATE INDEX idx_shipment_sender ON shipments(sender_id, created_at);
CREATE INDEX idx_driver_available ON drivers(is_available, rura_authorized);

-- Composite indexes for analytics
CREATE INDEX idx_shipment_analytics ON shipments(status, created_at, origin_district);
```

### Query Optimization

```python
# Bad: N+1 queries
shipments = Shipment.objects.all()
for s in shipments:
    print(s.sender.name)  # Extra query per shipment

# Good: Single query with join
shipments = Shipment.objects.select_related('sender').all()
for s in shipments:
    print(s.sender.name)  # No extra queries
```

### Partitioning

```sql
-- Partition shipments by month
CREATE TABLE shipments_2024_01 PARTITION OF shipments
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE shipments_2024_02 PARTITION OF shipments
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
```

## API Rate Limiting

**Year 1**:
- 100 requests/minute per user
- 1,000 requests/minute per IP

**Year 2**:
- Tiered limits based on user role:
  - Agent: 200 requests/minute
  - Driver: 100 requests/minute
  - Admin: Unlimited

**Implementation**:
```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'user': '200/minute',
    }
}
```

## Cost Projection

| Component | Current | Year 1 | Year 2 |
|-----------|---------|--------|--------|
| Web Servers | $200 | $600 | $2,000 |
| Database | $200 | $400 | $800 |
| Cache (Redis) | $50 | $150 | $400 |
| Storage | $50 | $100 | $300 |
| CDN | $0 | $100 | $300 |
| Monitoring | $0 | $100 | $200 |
| **Total/Month** | **$500** | **$1,450** | **$4,000** |
| **Total/Year** | **$6,000** | **$17,400** | **$48,000** |

## Performance Targets

| Metric | Current | Year 1 | Year 2 |
|--------|---------|--------|--------|
| Concurrent Users | 50 | 1,000 | 5,000 |
| API Response Time (p95) | 200ms | 300ms | 500ms |
| Uptime | 99% | 99.5% | 99.9% |
| Daily Shipments | 200 | 5,000 | 20,000 |

## Capacity Planning

### Calculation Method

```
Users per Server = (Server Capacity) / (Avg User Load)

Server Capacity = 4 workers × 100 requests/sec = 400 req/sec
Avg User Load = 2 requests/sec (during peak)

Users per Server = 400 / 2 = 200 concurrent users

For 5,000 users: 5,000 / 200 = 25 servers (with 20% buffer = 30 servers)
```

### Auto-Scaling Rules

```yaml
# Kubernetes HPA example
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ishemalink-web
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web
  minReplicas: 3
  maxReplicas: 30
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Disaster Recovery at Scale

**Year 1**:
- Daily backups
- 4-hour RTO
- 24-hour RPO

**Year 2**:
- Continuous replication
- 1-hour RTO
- 1-hour RPO
- Multi-AZ deployment within Rwanda

## Testing at Scale

### Load Testing Schedule

- **Monthly**: 2x expected peak load
- **Quarterly**: 5x expected peak load
- **Annually**: 10x expected peak load

### Load Test Scenarios

```python
# Locust test for 5,000 concurrent users
locust -f tests/locustfile.py --users 5000 --spawn-rate 100 --host https://ishemalink.rw
```

## Rollout Strategy

### Phase 1: Kigali Only (Months 1-3)
- 5,000 users
- 3 web servers
- Monitor and optimize

### Phase 2: Major Cities (Months 4-6)
- 15,000 users
- 6 web servers
- Add read replicas

### Phase 3: National (Months 7-12)
- 50,000 users
- 10+ web servers
- Full scaling infrastructure

## Success Metrics

- ✅ Handle 5,000 concurrent users without degradation
- ✅ 99.9% uptime during business hours
- ✅ < 500ms API response time (p95)
- ✅ Zero data loss during scaling operations
- ✅ < $1 infrastructure cost per active user/month

## Conclusion

IshemaLink's scalability plan ensures smooth growth from 500 to 50,000 users through:
- Horizontal scaling of application tier
- Database replication and partitioning
- Distributed caching
- Auto-scaling based on demand
- Comprehensive monitoring
- Cost-effective infrastructure

The system is designed to scale incrementally, allowing us to optimize at each stage while maintaining Rwanda data sovereignty and government compliance.
