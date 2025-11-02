# Docker Deployment Guide

This guide explains how to deploy the Resume Screening Web UI using Docker and Docker Compose.

## Prerequisites

- Docker 20.10 or higher
- Docker Compose 2.0 or higher

## Quick Start

### 1. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.production.example .env
```

Edit `.env` and set the required variables:

```bash
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=http://localhost,http://localhost:80
GUNICORN_WORKERS=4
LOG_LEVEL=WARNING
```

### 2. Build and Start

```bash
# Build the Docker image
docker-compose build

# Start the services
docker-compose up -d

# View logs
docker-compose logs -f
```

The application will be available at:
- Frontend: http://localhost
- API: http://localhost:8000
- Health Check: http://localhost:8000/health

### 3. Stop the Services

```bash
docker-compose down
```

To also remove volumes:

```bash
docker-compose down -v
```

## Production Deployment with Docker

### 1. Build Production Image

```bash
docker build -t resume-screening:latest .
```

### 2. Run with Production Settings

```bash
docker run -d \
  --name resume-screening \
  -p 8000:8000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-secret-key \
  -e CORS_ORIGINS=https://yourdomain.com \
  -e GUNICORN_WORKERS=4 \
  -v /path/to/uploads:/app/uploads \
  resume-screening:latest
```

### 3. Using Docker Compose for Production

Update `docker-compose.yml` with production settings and run:

```bash
docker-compose -f docker-compose.yml up -d
```

## Configuration

### Environment Variables

All environment variables from `.env.production.example` are supported:

- `FLASK_ENV`: Set to `production`
- `SECRET_KEY`: Strong random secret key
- `CORS_ORIGINS`: Comma-separated list of allowed origins
- `PORT`: API port (default: 8000)
- `GUNICORN_WORKERS`: Number of worker processes
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

### Volumes

The Docker setup uses volumes for persistent data:

- `uploads`: Stores uploaded files and session data

### Networking

Services communicate through Docker's internal network:

- `app`: Backend API service (port 8000)
- `nginx`: Web server and reverse proxy (ports 80, 443)

## SSL/HTTPS Setup

### Using Let's Encrypt with Docker

1. Install Certbot on the host:

```bash
sudo apt install certbot
```

2. Obtain certificates:

```bash
sudo certbot certonly --standalone -d yourdomain.com
```

3. Mount certificates in docker-compose.yml:

```yaml
nginx:
  volumes:
    - /etc/letsencrypt:/etc/letsencrypt:ro
```

4. Update nginx.conf to use SSL:

```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    # ... rest of config
}
```

## Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f nginx
```

### Check Container Status

```bash
docker-compose ps
```

### Health Check

```bash
curl http://localhost:8000/health
```

### Resource Usage

```bash
docker stats
```

## Maintenance

### Update Application

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose build
docker-compose up -d
```

### Backup Uploads

```bash
# Create backup
docker run --rm \
  -v resume-screening_uploads:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/uploads-backup-$(date +%Y%m%d).tar.gz /data

# Restore backup
docker run --rm \
  -v resume-screening_uploads:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/uploads-backup-YYYYMMDD.tar.gz -C /
```

### Clean Up Old Files

```bash
# Execute cleanup in running container
docker-compose exec app find /app/uploads -type f -mtime +1 -delete
```

## Troubleshooting

### Container Won't Start

Check logs:
```bash
docker-compose logs app
```

Common issues:
- Missing environment variables
- Port conflicts
- Volume permission issues

### API Not Accessible

1. Check if container is running:
```bash
docker-compose ps
```

2. Check container logs:
```bash
docker-compose logs app
```

3. Test health endpoint:
```bash
curl http://localhost:8000/health
```

### Frontend Not Loading

1. Check Nginx logs:
```bash
docker-compose logs nginx
```

2. Verify frontend files are built:
```bash
docker-compose exec nginx ls -la /usr/share/nginx/html
```

### Permission Issues

If you encounter permission issues with uploads:

```bash
# Fix permissions
docker-compose exec app chown -R appuser:appuser /app/uploads
```

## Scaling

### Horizontal Scaling

Scale the API service:

```bash
docker-compose up -d --scale app=3
```

Update nginx.conf to load balance:

```nginx
upstream api_backend {
    server app:8000;
    # Docker Compose will handle DNS round-robin
}
```

### Resource Limits

Add resource limits in docker-compose.yml:

```yaml
app:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G
      reservations:
        cpus: '1'
        memory: 1G
```

## Security Best Practices

1. **Don't expose unnecessary ports**: Only expose ports 80 and 443
2. **Use secrets**: Store sensitive data in Docker secrets
3. **Run as non-root**: The Dockerfile already uses a non-root user
4. **Keep images updated**: Regularly rebuild with latest base images
5. **Scan for vulnerabilities**: Use `docker scan resume-screening:latest`

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)

---

**Last Updated:** October 31, 2025
