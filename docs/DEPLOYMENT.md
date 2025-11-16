# Deployment Guide

## Overview

This guide covers deployment procedures for the Finance Tracker API, from local development setup to production environments.

## Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL 13+
- Redis 6+ (optional)
- Git

### Setup Instructions
```bash
# Clone repository
git clone <repository-url>
cd finance-tracker-api

# Setup environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
make dev

# Configure environment
cp .env.example .env
# Edit .env with your database settings

# Setup database
createdb finance_tracker
alembic upgrade head

# Run application
make run
```

### Development Environment Variables
```bash
# .env file for local development
DATABASE_URL=postgresql://username:password@localhost:5432/finance_tracker
SECRET_KEY=your-development-secret-key
DEBUG=true
LOG_LEVEL=DEBUG
REDIS_URL=redis://localhost:6379/0  # Optional
```

## Docker Deployment

### Build and Run
```bash
# Build image
docker build -t finance-tracker-api .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/db" \
  -e SECRET_KEY="your-secret-key" \
  finance-tracker-api
```

### Docker Compose Setup
```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/finance_tracker
      - SECRET_KEY=your-secret-key
      - DEBUG=false
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=finance_tracker
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Production Deployment

### Environment Configuration
```bash
# Required production environment variables
DATABASE_URL=postgresql://user:pass@host:5432/dbname
SECRET_KEY=your-super-secret-production-key

# Optional configuration
DEBUG=false
LOG_LEVEL=INFO
REDIS_URL=redis://host:6379/0
CORS_ORIGINS=["https://yourdomain.com"]
```

### Database Setup
```bash
# Create production database
createdb finance_tracker_production

# Run migrations
alembic upgrade head

# Verify database connection
python -c "from app.core.database import engine; print('Database connected successfully')"
```

### Application Server Setup
```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### Systemd Service Configuration
```ini
# /etc/systemd/system/finance-tracker.service
[Unit]
Description=Finance Tracker API
After=network.target postgresql.service

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory=/opt/finance-tracker-api
Environment=PATH=/opt/finance-tracker-api/venv/bin
EnvironmentFile=/opt/finance-tracker-api/.env
ExecStart=/opt/finance-tracker-api/venv/bin/gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable finance-tracker
sudo systemctl start finance-tracker
sudo systemctl status finance-tracker
```

### Reverse Proxy Configuration (Nginx)
```nginx
# /etc/nginx/sites-available/finance-tracker
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $server_name;
    }

    # Static files (if any)
    location /static/ {
        alias /opt/finance-tracker-api/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/finance-tracker /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### SSL/TLS Setup
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal (add to crontab)
0 12 * * * /usr/bin/certbot renew --quiet
```

## Health Checks and Monitoring

### Application Health Endpoints
```bash
# Basic health check
curl http://localhost:8000/

# Database connectivity check
curl http://localhost:8000/health/db

# Detailed system status
curl http://localhost:8000/health/detailed
```

### Log Management
```bash
# View application logs
sudo journalctl -u finance-tracker -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Application log rotation
sudo logrotate /etc/logrotate.d/finance-tracker
```

### Performance Monitoring
```bash
# Monitor system resources
htop
iostat -x 1

# Monitor database connections
sudo -u postgres psql -c "SELECT count(*) FROM pg_stat_activity;"

# Check application metrics
curl http://localhost:8000/metrics  # If metrics endpoint implemented
```

## Database Management

### Backup Procedures
```bash
# Create database backup
pg_dump finance_tracker > backup_$(date +%Y%m%d_%H%M%S).sql

# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="finance_tracker_backup_$DATE.sql"
pg_dump finance_tracker > $BACKUP_FILE
gzip $BACKUP_FILE

# Keep only last 7 days of backups
find /path/to/backups -name "*.sql.gz" -mtime +7 -delete
```

### Database Restoration
```bash
# Restore from backup
createdb finance_tracker_restored
psql finance_tracker_restored < backup_file.sql
```

### Migration Management
```bash
# Check current migration status
alembic current

# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Security Configuration

### Production Security Checklist
- [ ] Use HTTPS with valid SSL certificates
- [ ] Set strong SECRET_KEY (minimum 32 characters)
- [ ] Configure CORS origins properly
- [ ] Use environment variables for all secrets
- [ ] Enable database connection pooling
- [ ] Configure firewall rules (ports 80, 443, 22 only)
- [ ] Regular security updates
- [ ] Database user with minimal privileges
- [ ] Enable rate limiting
- [ ] Set up intrusion detection

### Firewall Configuration
```bash
# UFW firewall setup
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

## Scaling Considerations

### Horizontal Scaling
```bash
# Multiple application instances
gunicorn app.main:app \
  --workers $((2 * $(nproc) + 1)) \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Database Optimization
```sql
-- PostgreSQL performance tuning
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
SELECT pg_reload_conf();
```

### Load Balancer Configuration (Nginx)
```nginx
upstream finance_tracker_backend {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    location / {
        proxy_pass http://finance_tracker_backend;
    }
}
```

## Troubleshooting

### Common Issues and Solutions

**Database Connection Errors**
```bash
# Check database status
sudo systemctl status postgresql
sudo -u postgres psql -c "SELECT version();"

# Test connection
python -c "import psycopg2; psycopg2.connect('your-database-url')"
```

**Application Won't Start**
```bash
# Check logs
sudo journalctl -u finance-tracker -n 50

# Test configuration
python -m app.main --check-config

# Verify dependencies
pip check
```

**Performance Issues**
```bash
# Monitor database queries
sudo -u postgres psql -c "SELECT query, calls, total_time FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;"

# Check system resources
free -h
df -h
```

**SSL Certificate Issues**
```bash
# Check certificate status
sudo certbot certificates

# Test SSL configuration
openssl s_client -connect your-domain.com:443
```

This deployment guide provides comprehensive instructions for both development and production environments without platform-specific recommendations.
