# Deployment Guide

This guide provides instructions for deploying the Resume Screening Web UI application to production.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Architecture Overview](#architecture-overview)
- [Backend Deployment](#backend-deployment)
- [Frontend Deployment](#frontend-deployment)
- [Environment Configuration](#environment-configuration)
- [Production Checklist](#production-checklist)
- [Monitoring and Maintenance](#monitoring-and-maintenance)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Python**: 3.8 or higher
- **Node.js**: 18.x or higher
- **npm**: 9.x or higher
- **Operating System**: Linux (Ubuntu 20.04+ recommended) or similar Unix-based system
- **Memory**: Minimum 2GB RAM (4GB+ recommended)
- **Storage**: Minimum 10GB available space

### Required Software

- **Web Server**: Nginx or Apache (for serving static files and reverse proxy)
- **Process Manager**: systemd or supervisor (for managing Gunicorn)
- **SSL Certificate**: Let's Encrypt or commercial SSL certificate (recommended)

## Architecture Overview

The application consists of two main components:

1. **Backend API**: Flask application served by Gunicorn (WSGI server)
2. **Frontend**: React SPA built with Vite, served as static files

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│         Nginx (Port 80/443)     │
│  - Serves static frontend files │
│  - Reverse proxy to API         │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│    Gunicorn (Port 8000)         │
│    Flask API Application        │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Resume Screening Pipeline      │
│  (Python modules)               │
└─────────────────────────────────┘
```

## Backend Deployment

### Step 1: Prepare the Server

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install system dependencies for document processing
sudo apt install -y \
    build-essential \
    libpoppler-cpp-dev \
    pkg-config \
    python3-dev
```

### Step 2: Clone and Setup Application

```bash
# Create application directory
sudo mkdir -p /var/app/resume-screening
cd /var/app/resume-screening

# Clone your repository (or copy files)
git clone <your-repo-url> .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm
```

### Step 3: Configure Environment Variables

```bash
# Copy example environment file
cp .env.production.example .env.production

# Edit environment variables
nano .env.production
```

Set the following variables in `.env.production`:

```bash
FLASK_ENV=production
SECRET_KEY=<generate-a-strong-random-key>
CORS_ORIGINS=https://yourdomain.com
PORT=8000
GUNICORN_WORKERS=4
LOG_LEVEL=WARNING
UPLOAD_FOLDER=/var/app/resume-screening/uploads
```

**Generate a secure SECRET_KEY:**
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Step 4: Create Upload Directory

```bash
# Create uploads directory with proper permissions
sudo mkdir -p /var/app/resume-screening/uploads
sudo chown -R www-data:www-data /var/app/resume-screening/uploads
sudo chmod 755 /var/app/resume-screening/uploads
```

### Step 5: Test Gunicorn

```bash
# Load environment variables
export $(cat .env.production | xargs)

# Test Gunicorn
gunicorn -c gunicorn.conf.py wsgi:app
```

Press `Ctrl+C` to stop after verifying it starts successfully.

### Step 6: Create Systemd Service

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/resume-screening-api.service
```

Add the following content:

```ini
[Unit]
Description=Resume Screening API
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/app/resume-screening
Environment="PATH=/var/app/resume-screening/venv/bin"
EnvironmentFile=/var/app/resume-screening/.env.production
ExecStart=/var/app/resume-screening/venv/bin/gunicorn -c gunicorn.conf.py wsgi:app
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable resume-screening-api

# Start the service
sudo systemctl start resume-screening-api

# Check status
sudo systemctl status resume-screening-api
```

### Step 7: Setup Log Rotation

Create a logrotate configuration:

```bash
sudo nano /etc/logrotate.d/resume-screening-api
```

Add:

```
/var/log/resume-screening-api/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload resume-screening-api > /dev/null 2>&1 || true
    endscript
}
```

## Frontend Deployment

### Step 1: Build Frontend

On your development machine or CI/CD pipeline:

```bash
cd frontend

# Install dependencies
npm install

# Copy and configure production environment
cp .env.production.example .env.production
nano .env.production
```

Set the API URL in `.env.production`:

```bash
VITE_API_BASE_URL=https://api.yourdomain.com
```

Build the production bundle:

```bash
npm run build:prod
```

This creates an optimized build in the `frontend/dist` directory.

### Step 2: Deploy Static Files

Transfer the built files to your server:

```bash
# From your local machine
scp -r frontend/dist/* user@your-server:/var/www/resume-screening/
```

Or on the server:

```bash
# Create web directory
sudo mkdir -p /var/www/resume-screening

# Copy built files
sudo cp -r /var/app/resume-screening/frontend/dist/* /var/www/resume-screening/

# Set permissions
sudo chown -R www-data:www-data /var/www/resume-screening
sudo chmod -R 755 /var/www/resume-screening
```

### Step 3: Configure Nginx

Create Nginx configuration:

```bash
sudo nano /etc/nginx/sites-available/resume-screening
```

Add the following configuration:

```nginx
# Redirect HTTP to HTTPS
server {
    listen 80;
    listen [::]:80;
    server_name yourdomain.com www.yourdomain.com;
    
    return 301 https://$server_name$request_uri;
}

# HTTPS Server
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;

    # Frontend Static Files
    root /var/www/resume-screening;
    index index.html;

    # Gzip Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/json application/javascript;

    # Frontend Routes (SPA)
    location / {
        try_files $uri $uri/ /index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # API Proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeouts for long-running requests
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
        
        # File upload size limit
        client_max_body_size 50M;
    }

    # Health Check Endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        access_log off;
    }
}
```

Enable the site:

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/resume-screening /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

### Step 4: Setup SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test automatic renewal
sudo certbot renew --dry-run
```

## Environment Configuration

### Backend Environment Variables

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `FLASK_ENV` | Flask environment | `production` | Yes |
| `SECRET_KEY` | Flask secret key | `<random-string>` | Yes |
| `CORS_ORIGINS` | Allowed CORS origins | `https://yourdomain.com` | Yes |
| `PORT` | Gunicorn port | `8000` | No (default: 8000) |
| `GUNICORN_WORKERS` | Number of workers | `4` | No (default: auto) |
| `LOG_LEVEL` | Logging level | `WARNING` | No (default: WARNING) |
| `UPLOAD_FOLDER` | Upload directory | `/var/app/uploads` | No |

### Frontend Environment Variables

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `VITE_API_BASE_URL` | API base URL | `https://api.yourdomain.com` | Yes |

## Production Checklist

### Security

- [ ] Set strong `SECRET_KEY` in production
- [ ] Configure specific `CORS_ORIGINS` (not `*`)
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure security headers in Nginx
- [ ] Set proper file permissions (755 for directories, 644 for files)
- [ ] Disable debug mode (`DEBUG=False`)
- [ ] Review and restrict firewall rules

### Performance

- [ ] Configure appropriate number of Gunicorn workers
- [ ] Enable gzip compression in Nginx
- [ ] Set cache headers for static assets
- [ ] Optimize frontend bundle size
- [ ] Configure CDN (optional)

### Monitoring

- [ ] Set up application logging
- [ ] Configure log rotation
- [ ] Set up health check monitoring
- [ ] Configure error alerting
- [ ] Monitor disk space for uploads directory

### Backup

- [ ] Set up automated backups for uploads directory
- [ ] Document backup restoration procedure
- [ ] Test backup restoration process

## Monitoring and Maintenance

### View Application Logs

```bash
# View API logs
sudo journalctl -u resume-screening-api -f

# View Nginx access logs
sudo tail -f /var/log/nginx/access.log

# View Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Restart Services

```bash
# Restart API
sudo systemctl restart resume-screening-api

# Reload Nginx
sudo systemctl reload nginx
```

### Update Application

```bash
# Pull latest code
cd /var/app/resume-screening
git pull

# Activate virtual environment
source venv/bin/activate

# Update dependencies
pip install -r requirements.txt

# Restart service
sudo systemctl restart resume-screening-api
```

### Clean Up Old Upload Files

Create a cron job to clean up old files:

```bash
# Edit crontab
crontab -e

# Add this line to run cleanup daily at 2 AM
0 2 * * * find /var/app/resume-screening/uploads -type f -mtime +1 -delete
```

### Monitor Disk Usage

```bash
# Check disk usage
df -h

# Check uploads directory size
du -sh /var/app/resume-screening/uploads
```

## Troubleshooting

### API Not Starting

**Check service status:**
```bash
sudo systemctl status resume-screening-api
```

**Check logs:**
```bash
sudo journalctl -u resume-screening-api -n 50
```

**Common issues:**
- Missing environment variables
- Python dependencies not installed
- Port already in use
- Permission issues

### Frontend Not Loading

**Check Nginx configuration:**
```bash
sudo nginx -t
```

**Check Nginx logs:**
```bash
sudo tail -f /var/log/nginx/error.log
```

**Common issues:**
- Incorrect file paths
- Permission issues
- SSL certificate problems

### CORS Errors

**Verify CORS configuration:**
- Check `CORS_ORIGINS` in `.env.production`
- Ensure frontend URL matches exactly (including protocol and port)
- Check Nginx proxy headers

### File Upload Failures

**Check:**
- Upload directory permissions
- Disk space availability
- Nginx `client_max_body_size` setting
- Flask `MAX_CONTENT_LENGTH` setting

### Performance Issues

**Optimize:**
- Increase Gunicorn workers
- Add more server resources (CPU/RAM)
- Enable caching
- Optimize database queries (if applicable)
- Use CDN for static assets

## Additional Resources

- [Flask Deployment Documentation](https://flask.palletsprojects.com/en/latest/deploying/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Let's Encrypt Documentation](https://letsencrypt.org/docs/)
- [Vite Production Build](https://vitejs.dev/guide/build.html)

## Support

For issues or questions:
1. Check application logs
2. Review this documentation
3. Check GitHub issues
4. Contact system administrator

---

**Last Updated:** October 31, 2025
