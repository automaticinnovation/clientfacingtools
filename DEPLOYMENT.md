# Deployment Guide

Complete step-by-step deployment instructions for all automation tools.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Tool-Specific Configuration](#tool-specific-configuration)
6. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Operating System**: Linux, macOS, or Windows 10/11
- **Python**: 3.9 or higher
- **RAM**: 2GB minimum, 4GB recommended
- **Disk Space**: 5GB minimum
- **Docker** (optional but recommended): Latest stable version
- **Docker Compose** (optional): Version 2.0 or higher

### Required Accounts (Optional)

- SMTP email account (for notifications)
- SendGrid account (alternative to SMTP)
- Asana/Trello account (for intake processor integration)
- Google Cloud account (for Google Sheets integration)

## Local Development Setup

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd clientfacingtools
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor
```

**Important Settings to Configure:**

- `SECRET_KEY`: Generate a secure random key
- `DEFAULT_ADMIN_PASSWORD`: Change from default
- `SMTP_*`: Configure email settings
- `COMPANY_NAME`: Your company name
- `PRIMARY_COLOR` and `SECONDARY_COLOR`: Your brand colors

### Step 5: Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This script will:
- Verify Python version
- Check all dependencies
- Create required directories
- Validate configuration
- Initialize databases

### Step 6: Test Individual Tools

Run each tool to verify installation:

```bash
# Test Report Generator
cd tools/report_generator
streamlit run app.py --server.port 8501

# Test Intake Processor
cd ../intake_processor
streamlit run app.py --server.port 8502

# Test Status Dashboard
cd ../status_dashboard
streamlit run app.py --server.port 8503

# Test Approval Portal
cd ../approval_portal
streamlit run app.py --server.port 8504

# Test Data Exporter
cd ../data_exporter
streamlit run app.py --server.port 8505

# Test Workflow Tester
cd ../workflow_tester
streamlit run app.py --server.port 8506
```

Access tools at:
- Report Generator: http://localhost:8501
- Intake Processor: http://localhost:8502
- Status Dashboard: http://localhost:8503
- Approval Portal: http://localhost:8504
- Data Exporter: http://localhost:8505
- Workflow Tester: http://localhost:8506

## Docker Deployment

### Step 1: Build Docker Images

```bash
# Build all images
docker-compose build

# Or build specific tool
docker-compose build report_generator
```

### Step 2: Start Services

```bash
# Start all tools
docker-compose up -d

# Start specific tool
docker-compose up -d report_generator

# View logs
docker-compose logs -f

# View logs for specific tool
docker-compose logs -f report_generator
```

### Step 3: Verify Services

```bash
# Check running containers
docker-compose ps

# Access specific container
docker-compose exec report_generator bash
```

### Step 4: Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Production Deployment

### Option 1: Deploy on Cloud VM (AWS, GCP, Azure)

1. **Provision VM**
   - Ubuntu 22.04 LTS recommended
   - Minimum 2GB RAM, 2 vCPUs
   - 20GB disk space

2. **Install Docker**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   sudo usermod -aG docker $USER
   ```

3. **Clone and Configure**
   ```bash
   git clone <repository-url>
   cd clientfacingtools
   cp .env.example .env
   # Edit .env with production settings
   ```

4. **Deploy with Docker Compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

5. **Setup Reverse Proxy (Nginx)**
   ```bash
   sudo apt install nginx
   sudo cp nginx/automation-tools.conf /etc/nginx/sites-available/
   sudo ln -s /etc/nginx/sites-available/automation-tools.conf /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **Setup SSL with Let's Encrypt**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d yourdomain.com
   ```

### Option 2: Deploy on Heroku

1. **Install Heroku CLI**
   ```bash
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Login and Create App**
   ```bash
   heroku login
   heroku create your-app-name
   ```

3. **Deploy**
   ```bash
   git push heroku main
   ```

4. **Configure Environment**
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set DATABASE_URL=postgresql://...
   # Add other environment variables
   ```

### Option 3: Deploy on Streamlit Cloud

1. Fork the repository to your GitHub account

2. Go to [share.streamlit.io](https://share.streamlit.io)

3. Connect your GitHub repository

4. Deploy each tool separately:
   - App name: `report-generator`
   - Main file path: `tools/report_generator/app.py`
   - Repeat for each tool

5. Configure secrets in Streamlit Cloud dashboard

## Tool-Specific Configuration

### Report Generator

```bash
# Required environment variables
REPORT_STORAGE_PATH=./reports
MAX_REPORT_SIZE_MB=50
REPORT_RETENTION_DAYS=90

# Optional: Email delivery
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Intake Processor

```bash
# Required environment variables
INTAKE_STORAGE_PATH=./intake_data
MAX_ATTACHMENT_SIZE_MB=25

# Optional: Integrations
ASANA_ACCESS_TOKEN=your-token
TRELLO_API_KEY=your-key
TRELLO_TOKEN=your-token
```

### Status Dashboard

```bash
# Required environment variables
DASHBOARD_REFRESH_INTERVAL=30
MAX_DATA_POINTS=1000

# Optional: Alerts
ALERT_EMAIL_RECIPIENTS=admin@example.com,team@example.com
```

### Approval Portal

```bash
# Required environment variables
APPROVAL_LINK_EXPIRY_HOURS=168
APPROVAL_REMINDER_HOURS=48
MAX_APPROVAL_STAGES=10
```

### Data Exporter

```bash
# Required environment variables
EXPORT_STORAGE_PATH=./exports
EXPORT_LINK_EXPIRY_HOURS=72
MAX_EXPORT_SIZE_MB=500
```

### Workflow Tester

```bash
# Required environment variables
SANDBOX_MODE=True
TEST_DATA_PATH=./test_data
MAX_TEST_DURATION_MINUTES=30
```

## Database Setup (Optional)

For production, use PostgreSQL instead of SQLite:

### Install PostgreSQL

```bash
sudo apt install postgresql postgresql-contrib
```

### Create Database

```bash
sudo -u postgres psql
CREATE DATABASE automation_tools;
CREATE USER automation_user WITH PASSWORD 'secure-password';
GRANT ALL PRIVILEGES ON DATABASE automation_tools TO automation_user;
\q
```

### Update .env

```bash
DATABASE_URL=postgresql://automation_user:secure-password@localhost:5432/automation_tools
```

## Monitoring and Maintenance

### Log Management

```bash
# View application logs
tail -f logs/app.log

# Rotate logs (configured in loguru)
# Logs automatically rotate at 10MB and keep 30 days
```

### Backup

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
tar -czf backup_$DATE.tar.gz \
    reports/ \
    intake_data/ \
    exports/ \
    data.db \
    .env
```

### Health Checks

```bash
# Check if all services are running
docker-compose ps

# Check resource usage
docker stats

# Check logs for errors
docker-compose logs | grep -i error
```

## Security Best Practices

1. **Change Default Passwords**
   ```bash
   # Generate secure passwords
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Use HTTPS in Production**
   - Always use SSL/TLS certificates
   - Configure reverse proxy (Nginx/Apache)
   - Use Let's Encrypt for free certificates

3. **Restrict Access**
   - Enable authentication (`ENABLE_AUTH=True`)
   - Use strong passwords
   - Implement IP whitelisting if needed

4. **Regular Updates**
   ```bash
   # Update dependencies
   pip install --upgrade -r requirements.txt

   # Update Docker images
   docker-compose pull
   docker-compose up -d
   ```

5. **Backup Regularly**
   - Schedule daily backups
   - Store backups off-site
   - Test restoration procedures

## Troubleshooting

### Common Issues

**Issue: Port already in use**
```bash
# Find process using port
lsof -i :8501
# Kill process
kill -9 <PID>
```

**Issue: Permission denied**
```bash
# Fix permissions
chmod -R 755 .
chmod +x setup.sh
```

**Issue: Module not found**
```bash
# Reinstall dependencies
pip install --upgrade --force-reinstall -r requirements.txt
```

**Issue: Database locked**
```bash
# Stop all processes
docker-compose down
# Restart
docker-compose up -d
```

**Issue: Email not sending**
- Verify SMTP settings
- Check firewall rules
- Use app-specific password (Gmail)
- Test with: `python -m smtplib`

### Getting Help

1. Check logs: `docker-compose logs -f`
2. Verify configuration: `python shared/config.py`
3. Test connectivity: `ping`, `telnet`, `curl`
4. Review documentation in `docs/`
5. Contact your automation consultant

## Upgrading

### Minor Updates

```bash
git pull origin main
pip install --upgrade -r requirements.txt
docker-compose restart
```

### Major Updates

```bash
# Backup first!
./backup.sh

# Pull updates
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt

# Rebuild Docker images
docker-compose build

# Restart services
docker-compose down
docker-compose up -d

# Verify
docker-compose ps
```

## Maintenance Schedule

- **Daily**: Check logs, verify backups
- **Weekly**: Review security updates, check disk space
- **Monthly**: Update dependencies, review access logs
- **Quarterly**: Security audit, performance review

---

**Need Help?** Refer to the [Admin Configuration Guide](docs/ADMIN_GUIDE.md) or contact your automation consultant.
