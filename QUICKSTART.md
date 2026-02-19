# IshemaLink - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Option 1: Development Setup (Recommended for Testing)

```bash
# 1. Install Python 3.11+ (if not installed)
python --version

# 2. Clone and navigate
cd ishemalink

# 3. Run setup script
# On Windows:
setup.bat

# On Linux/Mac:
chmod +x setup.sh
./setup.sh

# 4. Start the server
python manage.py runserver

# 5. Open browser
http://localhost:8000/api/docs/
```

### Option 2: Docker (Production-like)

```bash
# 1. Install Docker Desktop

# 2. Create .env file
cp .env.example .env

# 3. Start all services
docker-compose -f docker-compose.prod.yml up -d

# 4. Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# 5. Create admin user
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# 6. Access
http://localhost/api/docs/
```

## 📝 Quick Test Workflow

### 1. Create a User (Agent)

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "agent1",
    "email": "agent1@test.com",
    "password": "testpass123",
    "phone": "0788123456",
    "role": "AGENT",
    "district": "Kigali",
    "sector": "Kimironko"
  }'
```

**Response**: You'll get a token. Save it!

### 2. Create a Shipment

```bash
curl -X POST http://localhost:8000/api/shipments/create/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN_HERE" \
  -d '{
    "shipment_type": "DOMESTIC",
    "origin_district": "Kigali",
    "origin_sector": "Kimironko",
    "destination_district": "Musanze",
    "destination_sector": "Muhoza",
    "cargo_type": "FOOD",
    "cargo_weight": 500,
    "cargo_value": 100000
  }'
```

**Response**: You'll get tracking_code and tariff

### 3. Initiate Payment

```bash
curl -X POST http://localhost:8000/api/payments/initiate/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN_HERE" \
  -d '{
    "shipment_id": 1,
    "phone_number": "0788123456",
    "provider": "MTN"
  }'
```

### 4. Simulate Payment Success (Webhook)

```bash
curl -X POST http://localhost:8000/api/payments/webhook/ \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TRANSACTION_ID_FROM_STEP_3",
    "status": "SUCCESS",
    "provider_reference": "MTN123456"
  }'
```

### 5. Track Shipment

```bash
curl http://localhost:8000/api/tracking/TRACKING_CODE/live/ \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

### 6. View Dashboard

```bash
curl http://localhost:8000/api/admin/dashboard/summary/ \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

## 🧪 Run Tests

```bash
# Unit tests
pytest tests/test_core.py -v

# With coverage
pytest --cov=. --cov-report=html

# Open coverage report
# Windows: start htmlcov/index.html
# Mac: open htmlcov/index.html
# Linux: xdg-open htmlcov/index.html

# Load test (requires running server)
locust -f tests/locustfile.py --users 100 --spawn-rate 10
# Open http://localhost:8089
```

## 📊 View API Documentation

1. Start server: `python manage.py runserver`
2. Open browser: http://localhost:8000/api/docs/
3. Try out endpoints interactively!

## 🔍 Check System Health

```bash
# Health check
curl http://localhost:8000/api/health/deep/

# Metrics
curl http://localhost:8000/api/ops/metrics/

# Security status
curl http://localhost:8000/api/test/security-health/ \
  -H "Authorization: Token YOUR_ADMIN_TOKEN"
```

## 🎯 Seed Test Data

```bash
# Create 1000 dummy shipments
curl -X POST http://localhost:8000/api/test/seed/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_ADMIN_TOKEN" \
  -d '{"count": 1000}'
```

## 📈 View Analytics

```bash
# Top routes
curl http://localhost:8000/api/analytics/routes/top/ \
  -H "Authorization: Token YOUR_TOKEN"

# Commodity breakdown
curl http://localhost:8000/api/analytics/commodities/breakdown/ \
  -H "Authorization: Token YOUR_TOKEN"

# Revenue heatmap
curl http://localhost:8000/api/analytics/revenue/heatmap/ \
  -H "Authorization: Token YOUR_TOKEN"

# Driver leaderboard
curl http://localhost:8000/api/analytics/drivers/leaderboard/ \
  -H "Authorization: Token YOUR_TOKEN"
```

## 🏛️ Government Integration

```bash
# Get EBM signature
curl -X POST http://localhost:8000/api/gov/ebm/sign-receipt/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "amount": 50000,
    "transaction_id": "TXN123"
  }'

# Verify driver license
curl http://localhost:8000/api/gov/rura/verify-license/DL001/ \
  -H "Authorization: Token YOUR_TOKEN"

# Generate customs manifest
curl -X POST http://localhost:8000/api/gov/customs/generate-manifest/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{"shipment_id": 1}'
```

## 🐛 Troubleshooting

### "Module not found" error
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Database connection error
```bash
# Make sure PostgreSQL is running
# Or use SQLite for testing (edit config/settings.py)

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Redis connection error
```bash
# Install Redis or comment out Redis-dependent features
# For testing, you can disable Celery and Channels temporarily
```

### Port already in use
```bash
# Use different port
python manage.py runserver 8001
```

## 📚 Next Steps

1. ✅ Read [README.md](README.md) for full documentation
2. ✅ Review [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
3. ✅ Check [TESTING_REPORT.md](docs/TESTING_REPORT.md) for test results
4. ✅ Study [INTERVIEW_PREP.md](docs/INTERVIEW_PREP.md) for technical interview
5. ✅ Review [RWANDA_CONTEXT.md](docs/RWANDA_CONTEXT.md) for local adaptations

## 🎓 For Grading/Review

### Key Files to Review
1. `core/services.py` - Main business logic
2. `apps/payments/services.py` - Mobile Money integration
3. `apps/government/services.py` - RRA/RURA integration
4. `tests/test_core.py` - Test suite
5. `docker-compose.prod.yml` - Production deployment
6. `docs/ARCHITECTURE.md` - System architecture

### Key Features to Test
1. ✅ Create shipment → Calculate tariff
2. ✅ Initiate payment → Webhook → Driver assignment
3. ✅ Real-time tracking (WebSocket)
4. ✅ Government integration (EBM, RURA)
5. ✅ Analytics endpoints
6. ✅ Load testing (2,000+ users)

### Documentation to Review
1. ✅ Integration Report (Domestic vs International)
2. ✅ Scalability Plan (50,000 users)
3. ✅ Rwanda Context Essay
4. ✅ Deployment Manual
5. ✅ Disaster Recovery Plan

## 💡 Tips

- Use the interactive API docs at `/api/docs/` - it's the easiest way to test
- Check `COMPLETION_CHECKLIST.md` for full feature list
- All endpoints require authentication except `/api/auth/login/` and `/api/auth/register/`
- Admin endpoints require admin user (create with `createsuperuser`)

## 🆘 Need Help?

1. Check the logs: `python manage.py runserver` shows errors
2. Review documentation in `docs/` folder
3. Check `COMPLETION_CHECKLIST.md` for implementation status
4. All code is commented and self-documenting

---

**Happy Testing! 🚀🇷🇼**
