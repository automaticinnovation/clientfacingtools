# Administrator Configuration Guide

Complete guide for administrators to configure and customize the automation tools for different clients.

## Table of Contents

1. [Initial Setup](#initial-setup)
2. [Branding Customization](#branding-customization)
3. [User Management](#user-management)
4. [Email Configuration](#email-configuration)
5. [Integration Setup](#integration-setup)
6. [Multi-Client Configuration](#multi-client-configuration)
7. [Security Settings](#security-settings)
8. [Monitoring and Logging](#monitoring-and-logging)

## Initial Setup

### Environment Configuration

The `.env` file controls all system settings. Key configurations:

```bash
# Application Settings
APP_NAME="Client Automation Tools"
APP_ENV=production
DEBUG=False
SECRET_KEY=<generate-secure-key>

# Authentication
ENABLE_AUTH=True
SESSION_TIMEOUT=3600
DEFAULT_ADMIN_EMAIL=admin@yourclient.com
DEFAULT_ADMIN_PASSWORD=<secure-password>
```

**Important:** Always change default passwords before deployment!

### Database Configuration

**Development (SQLite):**
```bash
DATABASE_URL=sqlite:///./data.db
```

**Production (PostgreSQL):**
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/automation_tools
```

## Branding Customization

### Company Logo

1. Add your client's logo to `static/logo.png`
2. Recommended size: 200x60 pixels (PNG format)
3. Transparent background preferred

### Brand Colors

Update in `.env`:
```bash
COMPANY_NAME="Acme Corporation"
PRIMARY_COLOR=#1f77b4
SECONDARY_COLOR=#ff7f0e
THEME=light  # or 'dark'
```

**Color Tips:**
- Use hex color codes (#RRGGBB)
- Test colors for accessibility
- Primary color appears in headers, buttons
- Secondary color for accents, charts

### Custom Styling

For advanced customization, edit `shared/ui_components.py`:

```python
def apply_branding():
    st.markdown(f"""
        <style>
        /* Add your custom CSS here */
        .custom-header {{
            background-color: {Config.PRIMARY_COLOR};
        }}
        </style>
    """, unsafe_allow_html=True)
```

## User Management

### Creating Admin Users

Currently uses simple authentication. For production:

1. Update `.env`:
   ```bash
   DEFAULT_ADMIN_EMAIL=admin@client.com
   DEFAULT_ADMIN_PASSWORD=SecureP@ssw0rd
   ```

2. For multiple users, implement user database:
   ```python
   # In shared/auth.py - extend SimpleAuth class
   ```

### Password Security

Generate secure passwords:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Session Management

Configure session timeout (in seconds):
```bash
SESSION_TIMEOUT=3600  # 1 hour
```

## Email Configuration

### SMTP Setup (Gmail Example)

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=notifications@yourclient.com
SMTP_PASSWORD=<app-specific-password>
SMTP_FROM=noreply@yourclient.com
SMTP_FROM_NAME="Acme Automation"
```

**Gmail App Passwords:**
1. Enable 2FA on Gmail account
2. Go to Security → App Passwords
3. Generate password for "Mail"
4. Use generated password in `.env`

### SendGrid Setup (Alternative)

```bash
SENDGRID_API_KEY=SG.xxxxxxxxxxxxxx
```

**To use SendGrid:**
1. Create account at sendgrid.com
2. Generate API key
3. Verify sender email
4. Update email_utils.py to use SendGrid

### Email Templates

Templates located in `templates/email/`:

**Create custom template:**
```html
<!-- templates/email/custom_notification.html -->
<!DOCTYPE html>
<html>
<head>
    <style>
        .header { background: {{primary_color}}; padding: 20px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{company_name}}</h1>
    </div>
    <div class="content">
        {{content}}
    </div>
</body>
</html>
```

## Integration Setup

### Asana Integration

For Intake Processor routing to Asana:

1. Get Asana Personal Access Token:
   - Go to Asana → Settings → Apps → Personal Access Tokens
   - Create new token

2. Update `.env`:
   ```bash
   ASANA_ACCESS_TOKEN=your-token-here
   ASANA_WORKSPACE_ID=your-workspace-id
   ```

3. Find Workspace ID:
   ```python
   import asana
   client = asana.Client.access_token('your-token')
   workspaces = client.workspaces.find_all()
   for workspace in workspaces:
       print(workspace['gid'], workspace['name'])
   ```

### Trello Integration

1. Get API credentials:
   - Go to https://trello.com/app-key
   - Get API Key
   - Generate Token

2. Update `.env`:
   ```bash
   TRELLO_API_KEY=your-api-key
   TRELLO_TOKEN=your-token
   TRELLO_BOARD_ID=your-board-id
   ```

### Google Sheets Integration

1. Create Google Cloud Project
2. Enable Google Sheets API
3. Create Service Account
4. Download credentials JSON
5. Save to `credentials/google-credentials.json`

6. Update `.env`:
   ```bash
   GOOGLE_CREDENTIALS_FILE=./credentials/google-credentials.json
   GOOGLE_SHEET_ID=your-sheet-id
   ```

### Slack Integration

For notifications to Slack:

1. Create Slack App
2. Enable Incoming Webhooks
3. Get Webhook URL

4. Update `.env`:
   ```bash
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
   ```

## Multi-Client Configuration

### Approach 1: Separate Deployments

Deploy separate instances for each client:

```bash
# Client A
cp .env .env.client_a
# Configure for Client A
docker-compose -f docker-compose.client_a.yml up -d

# Client B
cp .env .env.client_b
# Configure for Client B
docker-compose -f docker-compose.client_b.yml up -d
```

### Approach 2: Shared Deployment with Subdirectories

Configure separate data directories per client:

```bash
# .env
CLIENT_ID=client_a

REPORT_STORAGE_PATH=./data/${CLIENT_ID}/reports
INTAKE_STORAGE_PATH=./data/${CLIENT_ID}/intake
EXPORT_STORAGE_PATH=./data/${CLIENT_ID}/exports
```

### Approach 3: Subdomain Routing

Use reverse proxy (Nginx) to route by subdomain:

```nginx
# /etc/nginx/sites-available/automation-tools

# Client A
server {
    server_name clienta.automation.yourdomain.com;
    location / {
        proxy_pass http://localhost:8501;
    }
}

# Client B
server {
    server_name clientb.automation.yourdomain.com;
    location / {
        proxy_pass http://localhost:9501;
    }
}
```

## Security Settings

### Enable Authentication

```bash
ENABLE_AUTH=True
```

Disable only for internal, trusted networks.

### CORS Configuration

```bash
CORS_ENABLED=True
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Rate Limiting

```bash
RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60
```

### File Upload Security

```bash
MAX_ATTACHMENT_SIZE_MB=25
ALLOWED_FILE_TYPES=pdf,docx,xlsx,csv,jpg,png
```

**Never allow:** exe, bat, sh, py, js

### Data Retention

```bash
REPORT_RETENTION_DAYS=90
EXPORT_LINK_EXPIRY_HOURS=72
APPROVAL_LINK_EXPIRY_HOURS=168
```

## Monitoring and Logging

### Log Configuration

```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
LOG_FILE=./logs/app.log
LOG_ROTATION=10 MB
LOG_RETENTION=30 days
```

### Log Locations

- Application logs: `logs/app.log`
- Docker logs: `docker-compose logs -f`
- Nginx logs: `/var/log/nginx/`

### Monitoring with Sentry

```bash
ENABLE_MONITORING=True
SENTRY_DSN=https://your-sentry-dsn
```

### Health Checks

Built-in health checks available:
```bash
curl http://localhost:8501/_stcore/health
```

### Metrics Dashboard

Monitor application metrics:
- Request count
- Response times
- Error rates
- Resource usage

Access via Status Dashboard tool.

## Backup and Recovery

### Automated Backups

Create backup script (`backup.sh`):

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="backups"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup data
tar -czf $BACKUP_DIR/data_$DATE.tar.gz \
    reports/ \
    intake_data/ \
    exports/ \
    data.db

# Backup configuration
cp .env $BACKUP_DIR/.env_$DATE

# Cleanup old backups (keep last 30 days)
find $BACKUP_DIR -name "data_*.tar.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_DIR/data_$DATE.tar.gz"
```

Schedule with cron:
```bash
0 2 * * * /path/to/backup.sh
```

### Restoration

```bash
# Stop services
docker-compose down

# Restore data
tar -xzf backups/data_20240115_020000.tar.gz

# Restore configuration
cp backups/.env_20240115_020000 .env

# Restart services
docker-compose up -d
```

## Performance Tuning

### Database Optimization

For PostgreSQL:
```sql
-- Create indexes
CREATE INDEX idx_submissions_date ON submissions(submitted_at);
CREATE INDEX idx_approvals_status ON approvals(status);

-- Analyze tables
ANALYZE submissions;
ANALYZE approvals;
```

### Caching

Enable Redis caching:
```bash
ENABLE_CACHE=True
REDIS_URL=redis://localhost:6379/0
```

### Resource Limits

Docker resource limits in `docker-compose.yml`:
```yaml
services:
  report_generator:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

## Troubleshooting

### Common Issues

**Tools not starting:**
```bash
# Check logs
docker-compose logs report_generator

# Verify environment
docker-compose config

# Restart service
docker-compose restart report_generator
```

**Email not sending:**
```bash
# Test SMTP connection
python -c "
import smtplib
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('user@gmail.com', 'password')
print('SMTP connection successful')
"
```

**Permission errors:**
```bash
# Fix permissions
sudo chown -R 1000:1000 reports/ intake_data/ exports/
chmod -R 755 reports/ intake_data/ exports/
```

### Debug Mode

Enable detailed logging:
```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

**Warning:** Disable debug mode in production!

## Support and Maintenance

### Regular Maintenance Tasks

**Daily:**
- Review logs for errors
- Check disk space
- Verify backups completed

**Weekly:**
- Review user feedback
- Check for security updates
- Monitor performance metrics

**Monthly:**
- Update dependencies
- Review access logs
- Security audit
- Performance optimization

### Getting Help

1. Check logs: `docker-compose logs -f`
2. Review documentation in `docs/`
3. Test in sandbox mode first
4. Contact automation consultant

---

**Last Updated:** 2024
**Version:** 1.0
