# IshemaLink Disaster Recovery Plan

## Overview
This document outlines procedures for recovering IshemaLink from various disaster scenarios while maintaining data sovereignty within Rwanda.

## Recovery Time Objectives (RTO) & Recovery Point Objectives (RPO)

| Scenario | RTO | RPO |
|----------|-----|-----|
| Application Crash | 5 minutes | 0 (no data loss) |
| Database Failure | 30 minutes | 1 hour |
| Complete Server Failure | 4 hours | 24 hours |
| Data Center Outage | 8 hours | 24 hours |

## Backup Strategy

### Automated Daily Backups
- **Schedule**: Daily at 2:00 AM EAT
- **Retention**: 7 days rolling
- **Location**: Local storage + Rwanda-based S3-compatible storage
- **Encryption**: AES-256

### Backup Components
1. PostgreSQL database dump
2. Redis persistence files
3. Application configuration files
4. SSL certificates
5. Media files

## Recovery Procedures

### Scenario 1: Application Container Crash

**Detection**: Health check failure, monitoring alert

**Recovery Steps**:
```bash
# Docker auto-restart handles this
# Manual intervention if needed:
docker-compose -f docker-compose.prod.yml restart web
docker-compose -f docker-compose.prod.yml logs -f web
```

**Expected Recovery Time**: 2-5 minutes

### Scenario 2: Database Corruption

**Detection**: Database connection errors, data integrity issues

**Recovery Steps**:
```bash
# Stop application
docker-compose -f docker-compose.prod.yml stop web worker

# Restore from latest backup
gunzip /backups/ishemalink_YYYYMMDD_HHMMSS.sql.gz
docker-compose -f docker-compose.prod.yml exec db psql -U postgres -d ishemalink < backup.sql

# Restart services
docker-compose -f docker-compose.prod.yml start web worker

# Verify data integrity
docker-compose -f docker-compose.prod.yml exec web python manage.py check
```

**Expected Recovery Time**: 30-60 minutes

### Scenario 3: Complete Server Failure

**Detection**: Server unreachable, all services down

**Recovery Steps**:

1. **Provision New Server** (Rwanda-based)
   ```bash
   # Use backup server or provision new Ubuntu 20.04 instance
   ```

2. **Install Dependencies**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo apt install docker-compose -y
   ```

3. **Restore Application**
   ```bash
   git clone https://github.com/your-org/ishemalink.git
   cd ishemalink
   cp .env.backup .env
   ```

4. **Restore Database**
   ```bash
   # Copy latest backup from remote storage
   scp backup-server:/backups/latest.sql.gz .
   
   # Start database
   docker-compose -f docker-compose.prod.yml up -d db
   
   # Restore data
   gunzip latest.sql.gz
   docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres -d ishemalink < latest.sql
   ```

5. **Update DNS**
   ```bash
   # Point ishemalink.rw to new server IP
   # Wait for DNS propagation (5-30 minutes)
   ```

6. **Start All Services**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

**Expected Recovery Time**: 2-4 hours

### Scenario 4: Data Center Outage

**Detection**: All Rwanda data center services unreachable

**Recovery Steps**:

1. **Activate Secondary Data Center**
   - Switch to backup Rwanda data center (if available)
   - Or use temporary cloud instance within Rwanda

2. **Restore from Off-site Backup**
   ```bash
   # Retrieve backups from secondary location
   # Follow Scenario 3 recovery steps
   ```

3. **Notify Stakeholders**
   - MINICOM
   - RURA
   - Active users via SMS

4. **Update DNS to Secondary Location**

**Expected Recovery Time**: 4-8 hours

## Data Sovereignty Compliance

All disaster recovery procedures maintain data within Rwanda:
- Primary backups: Rwanda-based storage
- Secondary backups: Alternative Rwanda data center
- No data transfer outside Rwanda borders
- Compliance with Rwanda Data Protection Law

## Testing Schedule

| Test Type | Frequency | Last Tested | Next Test |
|-----------|-----------|-------------|-----------|
| Backup Restoration | Monthly | - | - |
| Application Recovery | Quarterly | - | - |
| Full DR Drill | Annually | - | - |

## Emergency Contacts

| Role | Name | Phone | Email |
|------|------|-------|-------|
| Lead Engineer | - | +250 788 XXX XXX | engineer@ishemalink.rw |
| Database Admin | - | +250 788 XXX XXX | dba@ishemalink.rw |
| MINICOM Contact | - | +250 788 XXX XXX | contact@minicom.gov.rw |
| RURA Contact | - | +250 788 XXX XXX | contact@rura.rw |

## Post-Recovery Checklist

- [ ] All services running and healthy
- [ ] Database integrity verified
- [ ] Recent transactions confirmed
- [ ] Payment gateway connections tested
- [ ] Government integrations (RRA/RURA) verified
- [ ] Monitoring and alerts active
- [ ] Backup schedule resumed
- [ ] Incident report completed
- [ ] Stakeholders notified of resolution

## Continuous Improvement

After each incident:
1. Document what happened
2. Analyze root cause
3. Update recovery procedures
4. Implement preventive measures
5. Train team on lessons learned

## Backup Verification

Monthly verification process:
```bash
# Restore backup to test environment
./deployment/test-restore.sh

# Run integrity checks
docker-compose -f docker-compose.test.yml exec web python manage.py check --deploy

# Verify critical data
docker-compose -f docker-compose.test.yml exec web python manage.py shell
>>> from core.models import Shipment
>>> Shipment.objects.count()
```

## Monitoring & Alerting

Critical alerts trigger immediate response:
- Database connection failure
- Disk space > 90%
- Memory usage > 90%
- Application error rate > 5%
- Payment gateway failures

Alert channels:
- SMS to on-call engineer
- Email to team
- Slack/Teams notification
