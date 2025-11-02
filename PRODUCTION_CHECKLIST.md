# Production Deployment Checklist

Use this checklist to ensure all steps are completed before deploying to production.

## Pre-Deployment

### Environment Setup

- [ ] Server provisioned with minimum requirements (2GB RAM, 10GB storage)
- [ ] Python 3.8+ installed
- [ ] Node.js 18+ installed
- [ ] Nginx or Apache installed
- [ ] SSL certificate obtained (Let's Encrypt or commercial)
- [ ] Domain name configured and DNS pointing to server
- [ ] Firewall configured (ports 80, 443 open)

### Configuration Files

- [ ] `.env.production` created and configured
- [ ] `SECRET_KEY` set to strong random value
- [ ] `CORS_ORIGINS` set to production domain(s)
- [ ] `frontend/.env.production` created with correct API URL
- [ ] All sensitive data removed from version control

### Code Preparation

- [ ] Latest code pulled from repository
- [ ] All tests passing
- [ ] Python dependencies installed in virtual environment
- [ ] spaCy language model downloaded
- [ ] Frontend built with production configuration
- [ ] Build artifacts verified (frontend/dist directory)

## Security

### Application Security

- [ ] `DEBUG` mode disabled (`FLASK_ENV=production`)
- [ ] Strong `SECRET_KEY` generated and set
- [ ] CORS configured with specific origins (not `*`)
- [ ] File upload validation enabled
- [ ] Maximum file size limits configured
- [ ] Input sanitization verified

### Server Security

- [ ] HTTPS enabled with valid SSL certificate
- [ ] HTTP redirects to HTTPS
- [ ] Security headers configured in Nginx
  - [ ] X-Frame-Options
  - [ ] X-Content-Type-Options
  - [ ] X-XSS-Protection
  - [ ] Content-Security-Policy
- [ ] Firewall rules configured
- [ ] SSH key-based authentication enabled
- [ ] Unnecessary services disabled
- [ ] System packages updated

### File Permissions

- [ ] Application files owned by appropriate user
- [ ] Upload directory has correct permissions (755)
- [ ] Sensitive files not world-readable
- [ ] Log files have appropriate permissions

## Performance

### Backend Optimization

- [ ] Gunicorn workers configured appropriately
- [ ] Worker count based on CPU cores (2 * cores + 1)
- [ ] Timeout values configured
- [ ] Preload app enabled in Gunicorn

### Frontend Optimization

- [ ] Production build created with minification
- [ ] Code splitting enabled
- [ ] Static assets optimized
- [ ] Gzip compression enabled in Nginx
- [ ] Cache headers configured for static assets
- [ ] CDN configured (optional)

### Database/Storage

- [ ] Upload directory has sufficient space
- [ ] Cleanup cron job configured
- [ ] Session cleanup mechanism enabled

## Deployment

### Backend Deployment

- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] Upload directory created with correct permissions
- [ ] Gunicorn configuration tested
- [ ] Systemd service file created
- [ ] Service enabled to start on boot
- [ ] Service started successfully
- [ ] Health check endpoint responding

### Frontend Deployment

- [ ] Production build completed successfully
- [ ] Static files copied to web server directory
- [ ] File permissions set correctly
- [ ] Nginx configuration created
- [ ] Nginx configuration tested (`nginx -t`)
- [ ] Nginx reloaded/restarted
- [ ] Frontend accessible via browser

### Nginx Configuration

- [ ] Virtual host configured
- [ ] SSL certificates configured
- [ ] HTTP to HTTPS redirect working
- [ ] API proxy configuration working
- [ ] Static file serving working
- [ ] Gzip compression enabled
- [ ] Cache headers configured
- [ ] Client max body size set (50M)
- [ ] Proxy timeouts configured (120s)

## Monitoring & Logging

### Logging Setup

- [ ] Application logging configured
- [ ] Log level set appropriately (WARNING for production)
- [ ] Log rotation configured
- [ ] Nginx access logs enabled
- [ ] Nginx error logs enabled
- [ ] Logs accessible and readable

### Monitoring

- [ ] Health check endpoint configured
- [ ] Uptime monitoring configured
- [ ] Disk space monitoring configured
- [ ] Error alerting configured
- [ ] Performance monitoring configured (optional)

## Testing

### Functional Testing

- [ ] Homepage loads correctly
- [ ] File upload works
- [ ] Job description upload validated
- [ ] Resume upload validated (minimum 3 files)
- [ ] Screening process starts
- [ ] Progress updates display correctly
- [ ] Results display correctly
- [ ] CSV export works
- [ ] New screening session works

### Error Handling

- [ ] Invalid file types rejected
- [ ] File size limits enforced
- [ ] Minimum resume count enforced
- [ ] API errors displayed to user
- [ ] Network errors handled gracefully
- [ ] 404 errors handled (SPA routing)
- [ ] 500 errors logged and displayed appropriately

### Cross-Browser Testing

- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile browsers (iOS Safari, Chrome Mobile)

### Performance Testing

- [ ] Page load time < 3 seconds
- [ ] API response time < 200ms (excluding processing)
- [ ] File upload works with maximum size files
- [ ] Multiple concurrent sessions work
- [ ] Memory usage acceptable under load

## Backup & Recovery

### Backup Setup

- [ ] Backup strategy defined
- [ ] Upload directory backup configured
- [ ] Backup schedule configured (daily recommended)
- [ ] Backup retention policy defined
- [ ] Backup storage location configured
- [ ] Backup restoration procedure documented

### Disaster Recovery

- [ ] Recovery procedure documented
- [ ] Backup restoration tested
- [ ] Rollback procedure defined
- [ ] Emergency contacts documented

## Documentation

### Technical Documentation

- [ ] Deployment guide reviewed (DEPLOYMENT.md)
- [ ] Environment variables documented
- [ ] Architecture documented
- [ ] API endpoints documented
- [ ] Troubleshooting guide available

### Operational Documentation

- [ ] Restart procedures documented
- [ ] Update procedures documented
- [ ] Backup procedures documented
- [ ] Monitoring procedures documented
- [ ] Emergency contacts listed

## Post-Deployment

### Verification

- [ ] Application accessible from public internet
- [ ] SSL certificate valid and trusted
- [ ] All features working as expected
- [ ] No console errors in browser
- [ ] No errors in application logs
- [ ] Health check endpoint responding
- [ ] Monitoring alerts configured and working

### Cleanup

- [ ] Development/test files removed from production
- [ ] Unnecessary services stopped
- [ ] Test data removed
- [ ] Debug endpoints disabled
- [ ] Verbose logging disabled

### Communication

- [ ] Stakeholders notified of deployment
- [ ] Users notified of new system (if applicable)
- [ ] Support team briefed
- [ ] Documentation shared with team

## Maintenance Schedule

### Daily

- [ ] Check application logs for errors
- [ ] Verify health check endpoint
- [ ] Monitor disk space usage

### Weekly

- [ ] Review application performance
- [ ] Check for security updates
- [ ] Verify backups are running
- [ ] Review error logs

### Monthly

- [ ] Update system packages
- [ ] Update Python dependencies (after testing)
- [ ] Update Node.js dependencies (after testing)
- [ ] Review and optimize performance
- [ ] Test backup restoration
- [ ] Review security configuration

### Quarterly

- [ ] Security audit
- [ ] Performance review
- [ ] Capacity planning review
- [ ] Documentation review and update

## Emergency Contacts

- **System Administrator**: [Name, Phone, Email]
- **Development Team**: [Contact Info]
- **Hosting Provider**: [Support Contact]
- **Domain Registrar**: [Support Contact]
- **SSL Certificate Provider**: [Support Contact]

## Rollback Plan

If deployment fails:

1. [ ] Stop the new application
2. [ ] Restore previous version from backup
3. [ ] Restart services
4. [ ] Verify old version is working
5. [ ] Investigate and fix issues
6. [ ] Document what went wrong

## Sign-Off

- [ ] Technical lead approval
- [ ] Security review completed
- [ ] Performance testing completed
- [ ] Documentation reviewed
- [ ] Deployment completed successfully

**Deployed By**: ___________________  
**Date**: ___________________  
**Version**: ___________________  

---

**Notes:**

Use this space to document any deployment-specific notes, issues encountered, or deviations from the standard process.

---

**Last Updated:** October 31, 2025
