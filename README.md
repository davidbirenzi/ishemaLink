# IshemaLink - Rwanda National Logistics Platform

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![Django 4.2](https://img.shields.io/badge/django-4.2-green.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

IshemaLink is Rwanda's national logistics platform connecting farmers, transporters, and markets with real-time tracking, mobile money payments, and government compliance.

## Features

- ✅ **Unified Booking**: Domestic and international shipments
- ✅ **Mobile Money**: MTN and Airtel Money integration
- ✅ **Real-time Tracking**: WebSocket-based live location
- ✅ **Government Integration**: RRA (EBM) and RURA compliance
- ✅ **Offline Support**: Works without internet, syncs when online
- ✅ **Analytics**: Business intelligence for MINICOM
- ✅ **High Concurrency**: Handles 5,000+ concurrent users
- ✅ **Data Sovereignty**: All data hosted in Rwanda

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (for production)

### Development Setup

```bash
# Clone repository
git clone https://github.com/your-org/ishemalink.git
cd ishemalink

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Access Points

- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/
- **Health Check**: http://localhost:8000/api/health/deep/

## API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/shipments/create/` | Create shipment |
| POST | `/api/payments/initiate/` | Initiate payment |
| POST | `/api/payments/webhook/` | Payment callback |
| GET | `/api/tracking/{code}/live/` | Live tracking |
| POST | `/api/notifications/broadcast/` | Broadcast to drivers |
| GET | `/api/admin/dashboard/summary/` | Dashboard stats |

### Government Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/gov/ebm/sign-receipt/` | EBM signature |
| GET | `/api/gov/rura/verify-license/{no}/` | Verify license |
| POST | `/api/gov/customs/generate-manifest/` | Customs manifest |
| GET | `/api/gov/audit/access-log/` | Audit trail |

### Analytics Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/routes/top/` | Top routes |
| GET | `/api/analytics/commodities/breakdown/` | Commodity stats |
| GET | `/api/analytics/revenue/heatmap/` | Revenue heatmap |
| GET | `/api/analytics/drivers/leaderboard/` | Driver performance |

## Testing

### Run Unit Tests

```bash
pytest tests/test_core.py -v
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html
```

### Load Testing

```bash
locust -f tests/locustfile.py --users 2000 --spawn-rate 100
```

### Security Scan

```bash
bandit -r . -ll
safety check
```

## Production Deployment

### Using Docker Compose

```bash
# Build and start all services
docker-compose -f docker-compose.prod.yml up -d --build

# Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Create superuser
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Manual Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions.

## Architecture

```
┌─────────────┐
│   Nginx     │  ← SSL/TLS, Load Balancing
└──────┬──────┘
       │
┌──────▼──────────────────────┐
│   Django Web Servers (3+)   │  ← API, WebSockets
└──────┬──────────────────────┘
       │
┌──────▼──────┐  ┌──────────┐
│ PostgreSQL  │  │  Redis   │  ← Data & Cache
└─────────────┘  └──────────┘
       │
┌──────▼──────────────────────┐
│   Celery Workers (2+)       │  ← Async Tasks
└─────────────────────────────┘
```

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed diagrams.

## Documentation

- [Deployment Manual](docs/DEPLOYMENT.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Disaster Recovery Plan](docs/DISASTER_RECOVERY.md)
- [Integration Report](docs/INTEGRATION_REPORT.md)
- [Scalability Plan](docs/SCALABILITY_PLAN.md)
- [Rwanda Context Essay](docs/RWANDA_CONTEXT.md)

## Project Structure

```
ishemalink/
├── apps/
│   ├── auth_module/      # Authentication
│   ├── domestic/         # Domestic shipments
│   ├── international/    # International shipments
│   ├── payments/         # Mobile Money integration
│   ├── notifications/    # SMS/Email service
│   ├── tracking/         # Real-time tracking
│   ├── government/       # RRA/RURA integration
│   └── analytics/        # Business intelligence
├── config/               # Django settings
├── core/                 # Core models & services
├── tests/                # Test suite
├── deployment/           # Docker, Nginx configs
└── docs/                 # Documentation
```

## Environment Variables

```bash
# Django
SECRET_KEY=<your-secret-key>
DEBUG=False
ALLOWED_HOSTS=ishemalink.rw,localhost

# Database
DB_NAME=ishemalink
DB_USER=postgres
DB_PASSWORD=<secure-password>
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://127.0.0.1:6379/0

# Mobile Money
MTN_MOMO_API=http://localhost:8001/mtn
AIRTEL_MONEY_API=http://localhost:8001/airtel
MOMO_CALLBACK_URL=https://ishemalink.rw/api/payments/webhook/
```

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License.

## Support

- **Email**: support@ishemalink.rw
- **Phone**: +250 788 XXX XXX
- **Office Hours**: Mon-Fri 8AM-5PM EAT

## Acknowledgments

- Ministry of Trade and Industry (MINICOM)
- Rwanda Utilities Regulatory Authority (RURA)
- Rwanda Revenue Authority (RRA)
- All farmers and drivers who participated in the pilot

---

**Built with ❤️ in Rwanda 🇷🇼**
