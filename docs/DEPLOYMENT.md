# IshemaLink Deployment Manual

## Prerequisites
- Ubuntu 20.04+ server
- Docker & Docker Compose installed
- Domain name pointed to server IP
- SSL certificates (Let's Encrypt recommended)

## Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt install docker-compose -y

# Create application user
sudo useradd -m -s /bin/bash ishemalink
sudo usermod -aG docker ishemalink
```

## Step 2: Clone Repository

```bash
sudo su - ishemalink
git clone https://github.com/your-org/ishemalink.git
cd ishemalink
```

## Step 3: Configure Environment

```bash
cp .env.example .env
nano .env

# Generate secret key
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Update .env with:
# - SECRET_KEY (generated above)
# - DB_PASSWORD (strong password)
# - ALLOWED_HOSTS (your domain)
```

## Step 4: SSL Certificates

```bash
# Install certbot
sudo apt install certbot -y

# Generate certificates
sudo certbot certonly --standalone -d ishemalink.rw

# Copy to deployment folder
sudo cp /etc/letsencrypt/live/ishemalink.rw/fullchain.pem deployment/ssl/cert.pem
sudo cp /etc/letsencrypt/live/ishemalink.rw/privkey.pem deployment/ssl/key.pem
```

## Step 5: Deploy Application

```bash
# Build and start services
docker-compose -f docker-compose.prod.yml up -d --build

# Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Create superuser
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

## Step 6: Setup Automated Backups

```bash
# Make backup script executable
chmod +x deployment/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add: 0 2 * * * /home/ishemalink/ishemalink/deployment/backup.sh
```

## Step 7: Monitoring

Access Prometheus metrics at: `https://ishemalink.rw/api/ops/metrics/`

## Step 8: Verify Deployment

```bash
# Check all services running
docker-compose -f docker-compose.prod.yml ps

# Check logs
docker-compose -f docker-compose.prod.yml logs -f web

# Test health endpoint
curl https://ishemalink.rw/api/health/deep/
```

## Troubleshooting

### Database Connection Issues
```bash
docker-compose -f docker-compose.prod.yml logs db
docker-compose -f docker-compose.prod.yml restart db
```

### Redis Connection Issues
```bash
docker-compose -f docker-compose.prod.yml restart redis
```

### Application Errors
```bash
docker-compose -f docker-compose.prod.yml logs web
docker-compose -f docker-compose.prod.yml exec web python manage.py check
```

## Scaling

To handle increased load:

```bash
# Scale web workers
docker-compose -f docker-compose.prod.yml up -d --scale web=4

# Scale celery workers
docker-compose -f docker-compose.prod.yml up -d --scale worker=3
```

## Data Sovereignty Compliance

All data is stored within Rwanda:
- Database: PostgreSQL on local server
- Cache: Redis on local server
- Backups: Local storage (can be synced to Rwanda-based S3-compatible storage)

## Security Checklist

- [x] DEBUG=False in production
- [x] Strong SECRET_KEY
- [x] SSL/TLS enabled
- [x] Database password secured
- [x] Firewall configured (ports 80, 443 only)
- [x] Regular security updates
- [x] Automated backups enabled
