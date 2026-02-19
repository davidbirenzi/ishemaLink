# Technical Interview Preparation Guide

## Interview Format (15 minutes)

### Part 1: Architecture Walkthrough (5 minutes)

**Expected Question**: "Explain why you chose your specific async strategy for payments."

**Key Points to Cover**:

1. **Problem Statement**
   - Mobile Money callbacks are asynchronous
   - Can't block HTTP request waiting for payment
   - Need to handle webhook at any time

2. **Solution: Celery + Webhooks**
   ```python
   # Step 1: Initiate payment (returns immediately)
   POST /api/payments/initiate/
   → Creates Payment record (status=PENDING)
   → Calls MoMo API
   → Returns transaction_id to user
   
   # Step 2: User confirms on phone
   # (happens outside our system)
   
   # Step 3: MoMo calls our webhook
   POST /api/payments/webhook/
   → Queues Celery task
   → Returns 200 OK immediately (< 100ms)
   
   # Step 4: Celery processes in background
   @shared_task
   def process_payment(data):
       → Update payment status
       → Get EBM signature
       → Assign driver
       → Send notifications
   ```

3. **Why This Approach**
   - ✅ Fast webhook response (MoMo requires < 5 sec)
   - ✅ Retry on failure (Celery handles this)
   - ✅ No blocking of web workers
   - ✅ Scalable (add more Celery workers)

4. **Alternative Considered**
   - Polling: ❌ Inefficient, delays
   - Synchronous: ❌ Blocks web worker
   - Message Queue: ✅ Chose Celery (Redis-backed)

### Part 2: Live Debugging (5 minutes)

**Expected Bug**: "Double Booking" race condition

**Scenario**:
```python
# Two requests try to book the same driver simultaneously
# Request A: Assign driver to shipment 1
# Request B: Assign driver to shipment 2
# Bug: Both succeed, driver double-booked
```

**How to Find the Bug**:

1. **Look for database queries without locking**
   ```python
   # BUGGY CODE
   driver = Driver.objects.filter(is_available=True).first()
   driver.is_available = False
   driver.save()
   # ❌ Race condition between filter and save
   ```

2. **The Fix**:
   ```python
   # CORRECT CODE
   @transaction.atomic
   def assign_driver(shipment_id):
       driver = Driver.objects.select_for_update().filter(
           is_available=True
       ).first()
       
       if not driver:
           raise ValueError("No available drivers")
       
       driver.is_available = False
       driver.save()
       
       shipment.driver = driver
       shipment.save()
   # ✅ select_for_update() locks the row
   ```

3. **Explain the Solution**
   - `select_for_update()` acquires database lock
   - Other transactions wait until lock released
   - Ensures only one request can assign driver
   - Wrapped in `@transaction.atomic` for rollback

**Testing the Fix**:
```python
def test_concurrent_assignment():
    from threading import Thread
    
    def assign():
        service.assign_driver(shipment.id)
    
    t1 = Thread(target=assign)
    t2 = Thread(target=assign)
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Only one should succeed
    assert Driver.objects.filter(is_available=False).count() == 1
```

### Part 3: Rwanda Context Quiz (5 minutes)

**Expected Question**: "How does your system handle a 4-hour internet outage in Nyamagabe?"

**Answer Structure**:

1. **Acknowledge the Reality**
   - Rural Rwanda has intermittent connectivity
   - Nyamagabe is mountainous, poor signal
   - Agents can't wait for internet to work

2. **Offline-First Architecture**
   ```
   Mobile App (Agent in Nyamagabe)
   ↓
   Local SQLite Database
   ↓
   Sync Queue (stores pending actions)
   ↓
   When online → POST to API
   ↓
   Server processes and confirms
   ```

3. **Specific Implementation**
   ```javascript
   // Mobile app code
   async function createShipment(data) {
       // Always save locally first
       const localId = await localDB.shipments.add({
           ...data,
           synced: false,
           created_at: Date.now()
       });
       
       // Try to sync if online
       if (navigator.onLine) {
           try {
               const response = await api.post('/shipments/create/', data);
               await localDB.shipments.update(localId, {
                   synced: true,
                   server_id: response.data.id
               });
           } catch (error) {
               // Will retry later
               console.log('Will sync when online');
           }
       }
       
       return localId;
   }
   
   // Background sync when connection restored
   window.addEventListener('online', () => {
       syncQueue.processAll();
   });
   ```

4. **Conflict Resolution**
   - Server timestamp wins
   - Duplicate detection by tracking_code
   - Agent notified if sync fails

5. **SMS Fallback**
   - Critical updates via SMS (no internet needed)
   - Agent can create shipment via USSD
   - Example: `*182*8*1#` → Create shipment menu

6. **Business Impact**
   - ✅ Agent never blocked
   - ✅ 100% data capture
   - ✅ Sync happens automatically
   - ✅ Works on any phone (even feature phones via USSD)

## Additional Likely Questions

### Q: "Why Django instead of FastAPI?"

**Answer**:
- Django ORM excellent for complex relationships
- Built-in admin panel for operations team
- Mature ecosystem (Celery, Channels)
- Rwanda has Django talent pool
- FastAPI considered but Django's batteries-included approach better for MVP

### Q: "How do you ensure payment → driver assignment is atomic?"

**Answer**:
```python
@transaction.atomic
def confirm_payment_and_dispatch(payment_id):
    # All operations in single transaction
    payment.status = 'SUCCESS'
    payment.save()
    
    ebm_signature = rra.sign_receipt(...)
    shipment.ebm_signature = ebm_signature
    
    driver = find_available_driver()
    shipment.driver = driver
    shipment.status = 'ASSIGNED'
    shipment.save()
    
    # If ANY step fails, ALL rollback
```

### Q: "How do you handle 5,000 concurrent users?"

**Answer**:
- Horizontal scaling: 10+ web servers behind load balancer
- Database read replicas for analytics queries
- Redis caching for hot data (driver availability)
- Connection pooling (PgBouncer)
- Auto-scaling based on CPU/memory metrics

### Q: "What if RRA's EBM API is down?"

**Answer**:
- Retry with exponential backoff (Celery)
- Queue shipments for later EBM signing
- Alert operations team
- Fallback: Manual EBM entry (temporary)
- SLA with RRA for 99.5% uptime

## Key Talking Points

### Technical Strengths
1. ✅ ACID transactions prevent data corruption
2. ✅ Async processing for scalability
3. ✅ Offline-first for Rwanda context
4. ✅ Comprehensive testing (90%+ coverage)
5. ✅ Production-ready deployment (Docker)

### Rwanda-Specific Adaptations
1. ✅ Mobile Money (not credit cards)
2. ✅ District-based routing (not street addresses)
3. ✅ SMS notifications (not just push)
4. ✅ Offline support (intermittent connectivity)
5. ✅ Government integration (EBM, RURA)

### Scalability Approach
1. ✅ Horizontal scaling (add more servers)
2. ✅ Database optimization (indexes, caching)
3. ✅ Load testing (2,000+ concurrent users)
4. ✅ Monitoring (Prometheus, Grafana)
5. ✅ Auto-scaling (Kubernetes HPA)

## Practice Scenarios

### Scenario 1: System is slow during harvest season

**Diagnosis**:
1. Check Prometheus metrics
2. Identify bottleneck (likely database)
3. Add read replicas
4. Implement caching
5. Scale web workers

### Scenario 2: Payment webhook not received

**Diagnosis**:
1. Check MoMo API logs
2. Verify callback URL accessible
3. Check firewall rules
4. Manual payment verification API
5. Retry mechanism

### Scenario 3: Driver app crashes

**Diagnosis**:
1. Check error logs (Sentry)
2. Identify crash point
3. Deploy hotfix
4. Notify affected drivers
5. Post-mortem analysis

## Confidence Boosters

- ✅ You've built a production-ready system
- ✅ You understand Rwanda's context deeply
- ✅ You've considered edge cases
- ✅ You have testing to prove it works
- ✅ You can explain your decisions clearly

## Final Tips

1. **Be Honest**: If you don't know, say so and explain how you'd find out
2. **Think Aloud**: Interviewer wants to see your thought process
3. **Ask Questions**: Clarify requirements before diving in
4. **Use Examples**: Reference your actual code
5. **Stay Calm**: You know this system better than anyone

**You've got this! 🚀🇷🇼**
