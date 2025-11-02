# Quick Reference Guide

Quick commands and configurations for common deployment tasks.

## Environment Setup

### Generate Secret Key
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Create Production Environment File
```bash
cp .env.production.example .env.production
nano .env.production
```

## Local Development

### Start Backend (Development)
```bash
python run_api.py
```

### Start Frontend (Development)
```bash
cd frontend
npm run dev
```

### Run Tests
```bash
pytest tests/
```

## Production Deployment

### Traditional Server

#### Install Dependencies
```bash
# Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Frontend
cd frontend
npm install
npm run build:prod
```

#### Start Production Server
```bash
# Using the helper script
bash scripts/start-production.sh

# Or manually with Gunicorn
source venv/bin/activate
export $(cat .env.production | xargs)
gunicorn -c gunicorn.conf.py wsgi:app
```

#### Systemd Service Commands
```bash
# Start service
sudo systemctl start resume-screening-api

# Stop service
sudo systemctl stop resume-screening-api

# Restart service
sudo systemctl restart resume-screening-api

# View status
sudo systemctl status resume-screening-api

# View logs
sudo journalctl -u resume-screening-api -f
```

#### Nginx Commands
```bash
# Test configuration
sudo nginx -t

# Reload configuration
sudo systemctl reload nginx

# Restart Nginx
sudo systemctl restart nginx

# View error logs
sudo tail -f /var/log/nginx/error.log

# View access logs
sudo tail -f /var/log/nginx/access.log
```

### Docker Deployment

#### Build and Start
```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

#### Docker Commands
```bash
# View running containers
docker-compose ps

# Execute command in container
docker-compose exec app bash

# View container logs
docker-compose logs -f app

# Restart specific service
docker-compose restart app

# Rebuild and restart
docker-compose up -d --build
```

## Maintenance

### Update Application
```bash
# Pull latest code
git pull

# Update backend dependencies
source venv/bin/activate
pip install -r requirements.txt

# Rebuild frontend
cd frontend
npm install
npm run build:prod

# Restart services
sudo systemctl restart resume-screening-api
sudo systemctl reload nginx
```

### Clean Up Old Files
```bash
# Manual cleanup (files older than 1 day)
find /var/app/resume-screening/uploads -type f -mtime +1 -delete

# Add to crontab for automatic cleanup
crontab -e
# Add: 0 2 * * * find /var/app/resume-screening/uploads -type f -mtime +1 -delete
```

### Backup Uploads Directory
```bash
# Create backup
tar -czf uploads-backup-$(date +%Y%m%d).tar.gz uploads/

# Restore backup
tar -xzf uploads-backup-YYYYMMDD.tar.gz
```

### View Disk Usage
```bash
# Overall disk usage
df -h

# Uploads directory size
du -sh uploads/

# Find large files
find uploads/ -type f -size +10M -exec ls -lh {} \;
```

## Monitoring

### Check Application Health
```bash
# Health check endpoint
curl http://localhost:8000/health

# With HTTPS
curl https://yourdomain.com/health
```

### Monitor Logs
```bash
# Application logs (systemd)
sudo journalctl -u resume-screening-api -f

# Application logs (Docker)
docker-compose logs -f app

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Check Resource Usage
```bash
# CPU and memory usage
top

# Specific process
ps aux | grep gunicorn

# Docker resource usage
docker stats
```

## Troubleshooting

### Restart Everything
```bash
# Traditional deployment
sudo systemctl restart resume-screening-api
sudo systemctl reload nginx

# Docker deployment
docker-compose restart
```

### Check Service Status
```bash
# Systemd service
sudo systemctl status resume-screening-api

# Docker containers
docker-compose ps

# Nginx
sudo systemctl status nginx
```

### View Recent Errors
```bash
# Application errors (last 50 lines)
sudo journalctl -u resume-screening-api -n 50

# Nginx errors (last 50 lines)
sudo tail -n 50 /var/log/nginx/error.log

# Docker errors
docker-compose logs --tail=50 app
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Upload test (requires files)
curl -X POST http://localhost:8000/api/upload \
  -F "jobDescription=@job.txt" \
  -F "resumes=@resume1.pdf" \
  -F "resumes=@resume2.pdf" \
  -F "resumes=@resume3.pdf"
```

### Fix Common Issues

#### Port Already in Use
```bash
# Find process using port 8000
sudo lsof -i :8000

# Kill process
sudo kill -9 <PID>
```

#### Permission Denied
```bash
# Fix upload directory permissions
sudo chown -R www-data:www-data /var/app/resume-screening/uploads
sudo chmod 755 /var/app/resume-screening/uploads
```

#### Out of Disk Space
```bash
# Clean up old uploads
find /var/app/resume-screening/uploads -type f -mtime +1 -delete

# Clean up Docker
docker system prune -a
```

## Configuration Files

### Key Configuration Files
- `.env.production` - Backend environment variables
- `frontend/.env.production` - Frontend environment variables
- `gunicorn.conf.py` - Gunicorn WSGI server configuration
- `nginx.conf` - Nginx web server configuration (Docker)
- `/etc/nginx/sites-available/resume-screening` - Nginx site config (traditional)
- `/etc/systemd/system/resume-screening-api.service` - Systemd service file

### Edit Configuration
```bash
# Backend environment
nano .env.production

# Frontend environment
nano frontend/.env.production

# Gunicorn config
nano gunicorn.conf.py

# Nginx config (traditional)
sudo nano /etc/nginx/sites-available/resume-screening

# Systemd service
sudo nano /etc/systemd/system/resume-screening-api.service
```

## SSL/HTTPS

### Let's Encrypt Certificate
```bash
# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Renew certificate (manual)
sudo certbot renew

# Test renewal
sudo certbot renew --dry-run

# View certificate info
sudo certbot certificates
```

## Performance Tuning

### Adjust Gunicorn Workers
```bash
# Edit .env.production
nano .env.production
# Set: GUNICORN_WORKERS=8

# Restart service
sudo systemctl restart resume-screening-api
```

### Nginx Cache Configuration
Add to Nginx config:
```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=100m;

location /api/ {
    proxy_cache api_cache;
    proxy_cache_valid 200 5m;
    # ... rest of config
}
```

## Security

### Update System Packages
```bash
sudo apt update
sudo apt upgrade -y
```

### Check for Security Updates
```bash
# Python packages
pip list --outdated

# Node packages
cd frontend
npm outdated
```

### Review Logs for Suspicious Activity
```bash
# Check for failed requests
sudo grep "40[0-9]" /var/log/nginx/access.log | tail -n 20

# Check for server errors
sudo grep "50[0-9]" /var/log/nginx/access.log | tail -n 20
```

## Useful Aliases

Add to `~/.bashrc` or `~/.bash_aliases`:

```bash
# Resume Screening aliases
alias rs-logs='sudo journalctl -u resume-screening-api -f'
alias rs-restart='sudo systemctl restart resume-screening-api'
alias rs-status='sudo systemctl status resume-screening-api'
alias rs-nginx='sudo systemctl reload nginx'
alias rs-health='curl http://localhost:8000/health'
```

Then reload: `source ~/.bashrc`

---

**Last Updated:** October 31, 2025
