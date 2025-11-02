# Deployment Files Overview

This document provides an overview of all deployment-related files created for the Resume Screening Web UI.

## Configuration Files

### Backend Configuration

| File | Purpose | Location |
|------|---------|----------|
| `wsgi.py` | WSGI entry point for production | Root directory |
| `gunicorn.conf.py` | Gunicorn server configuration | Root directory |
| `.env.production.example` | Example production environment variables | Root directory |
| `api/config.py` | Flask configuration classes (updated) | `api/` directory |

### Frontend Configuration

| File | Purpose | Location |
|------|---------|----------|
| `frontend/vite.config.ts` | Vite build configuration (updated) | `frontend/` directory |
| `frontend/package.json` | NPM scripts including build:prod (updated) | `frontend/` directory |
| `frontend/.env.production.example` | Example frontend environment variables | `frontend/` directory |

### Web Server Configuration

| File | Purpose | Location |
|------|---------|----------|
| `nginx.conf` | Nginx configuration for Docker | Root directory |
| See DEPLOYMENT.md | Nginx configuration for traditional deployment | `/etc/nginx/sites-available/` |

## Docker Files

| File | Purpose | Location |
|------|---------|----------|
| `Dockerfile` | Multi-stage Docker build configuration | Root directory |
| `docker-compose.yml` | Docker Compose orchestration | Root directory |
| `.dockerignore` | Files to exclude from Docker build | Root directory |

## Deployment Scripts

| File | Purpose | Location |
|------|---------|----------|
| `scripts/deploy.sh` | Automated deployment preparation script | `scripts/` directory |
| `scripts/start-production.sh` | Start production server locally | `scripts/` directory |

### Script Permissions

Make scripts executable on Unix systems:
```bash
chmod +x scripts/deploy.sh
chmod +x scripts/start-production.sh
```

## Documentation

| File | Purpose | Location |
|------|---------|----------|
| `DEPLOYMENT.md` | Complete deployment guide for traditional servers | Root directory |
| `DOCKER_DEPLOYMENT.md` | Docker and container deployment guide | Root directory |
| `PRODUCTION_CHECKLIST.md` | Pre-deployment checklist | Root directory |
| `QUICK_REFERENCE.md` | Quick command reference | Root directory |
| `DEPLOYMENT_FILES.md` | This file - overview of deployment files | Root directory |

## CI/CD

| File | Purpose | Location |
|------|---------|----------|
| `.github/workflows/deploy.yml.example` | GitHub Actions workflow example | `.github/workflows/` directory |

To use: Copy to `.github/workflows/deploy.yml` and configure secrets.

## File Structure

```
resume-screening-ai/
├── .dockerignore                          # Docker build exclusions
├── .env.production.example                # Backend environment template
├── Dockerfile                             # Docker image definition
├── docker-compose.yml                     # Docker orchestration
├── gunicorn.conf.py                       # Gunicorn configuration
├── nginx.conf                             # Nginx configuration (Docker)
├── wsgi.py                                # WSGI entry point
├── DEPLOYMENT.md                          # Traditional deployment guide
├── DOCKER_DEPLOYMENT.md                   # Docker deployment guide
├── PRODUCTION_CHECKLIST.md                # Deployment checklist
├── QUICK_REFERENCE.md                     # Command reference
├── DEPLOYMENT_FILES.md                    # This file
├── README.md                              # Updated with deployment info
│
├── .github/
│   └── workflows/
│       └── deploy.yml.example             # CI/CD workflow template
│
├── api/
│   ├── config.py                          # Updated with ProductionConfig
│   └── ...
│
├── frontend/
│   ├── .env.production.example            # Frontend environment template
│   ├── package.json                       # Updated with build:prod script
│   ├── vite.config.ts                     # Updated with production config
│   └── ...
│
└── scripts/
    ├── deploy.sh                          # Deployment automation
    └── start-production.sh                # Local production start
```

## Configuration Steps

### 1. Backend Environment

```bash
# Copy and edit backend environment
cp .env.production.example .env.production
nano .env.production
```

Required variables:
- `SECRET_KEY` - Generate with: `python3 -c "import secrets; print(secrets.token_hex(32))"`
- `CORS_ORIGINS` - Your production domain(s)
- `PORT` - API port (default: 8000)
- `GUNICORN_WORKERS` - Number of workers (default: 4)

### 2. Frontend Environment

```bash
# Copy and edit frontend environment
cp frontend/.env.production.example frontend/.env.production
nano frontend/.env.production
```

Required variables:
- `VITE_API_BASE_URL` - Your production API URL

### 3. Choose Deployment Method

#### Option A: Traditional Server
Follow `DEPLOYMENT.md` for step-by-step instructions.

#### Option B: Docker
Follow `DOCKER_DEPLOYMENT.md` for containerized deployment.

## Quick Start

### Traditional Deployment

```bash
# 1. Configure environment
cp .env.production.example .env.production
cp frontend/.env.production.example frontend/.env.production
# Edit both files with your settings

# 2. Run deployment script
bash scripts/deploy.sh

# 3. Follow DEPLOYMENT.md for server setup
```

### Docker Deployment

```bash
# 1. Configure environment
cp .env.production.example .env

# 2. Build and start
docker-compose build
docker-compose up -d

# 3. Check status
docker-compose ps
docker-compose logs -f
```

## Verification

After deployment, verify:

1. **Health Check**: `curl https://yourdomain.com/health`
2. **Frontend**: Visit `https://yourdomain.com`
3. **API**: Test upload endpoint
4. **Logs**: Check for errors
5. **SSL**: Verify certificate is valid

## Maintenance

### Update Application

**Traditional:**
```bash
git pull
bash scripts/deploy.sh
sudo systemctl restart resume-screening-api
```

**Docker:**
```bash
git pull
docker-compose build
docker-compose up -d
```

### View Logs

**Traditional:**
```bash
sudo journalctl -u resume-screening-api -f
```

**Docker:**
```bash
docker-compose logs -f
```

### Backup

```bash
# Backup uploads
tar -czf uploads-backup-$(date +%Y%m%d).tar.gz uploads/
```

## Support

For detailed instructions, refer to:
- **DEPLOYMENT.md** - Traditional server deployment
- **DOCKER_DEPLOYMENT.md** - Docker deployment
- **PRODUCTION_CHECKLIST.md** - Pre-deployment checklist
- **QUICK_REFERENCE.md** - Common commands

## Security Notes

1. **Never commit** `.env.production` or `frontend/.env.production` to version control
2. **Always use** strong random values for `SECRET_KEY`
3. **Configure** specific CORS origins (not `*`)
4. **Enable** HTTPS with valid SSL certificates
5. **Keep** dependencies updated
6. **Monitor** logs for suspicious activity
7. **Backup** regularly

## Troubleshooting

If deployment fails:

1. Check configuration files are properly set
2. Verify all required environment variables are set
3. Review logs for specific errors
4. Consult DEPLOYMENT.md troubleshooting section
5. Check QUICK_REFERENCE.md for common commands

---

**Last Updated:** October 31, 2025
