# Quick Start Guide

Get up and running with the Client-Facing Automation Tools in 5 minutes.

## Prerequisites

- Python 3.9 or higher
- 2GB RAM minimum
- Modern web browser

## Installation (5 minutes)

### Step 1: Download and Setup

```bash
# Clone the repository
git clone <repository-url>
cd clientfacingtools

# Run the automated setup script
chmod +x setup.sh
./setup.sh
```

The setup script will:
- ✓ Check Python version
- ✓ Create virtual environment
- ✓ Install all dependencies
- ✓ Create required directories
- ✓ Generate configuration file
- ✓ Create sample data

### Step 2: Configure Environment

```bash
# Edit the .env file with your settings
nano .env
```

**Minimum required changes:**
```bash
# Change the default admin password
DEFAULT_ADMIN_PASSWORD=YourSecurePassword123!

# Add your company name
COMPANY_NAME="Your Company Name"

# Optional: Configure email (for notifications)
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

Save and close the file.

### Step 3: Run Your First Tool

```bash
# Activate virtual environment
source venv/bin/activate

# Run the Report Generator
cd tools/report_generator
streamlit run app.py
```

Your browser will open automatically to http://localhost:8501

**Default Login:**
- Username: `admin@example.com`
- Password: `changeme` (or what you set in .env)

## Quick Tour

### 1. Report Generator (Port 8501)

**Try this:**
1. Click "Data Sources" → "Add New Data Source"
2. Select "Sample Data" → "Sales Data"
3. Click "Create Report"
4. Fill in report name
5. Select your data source
6. Click "Generate Report"
7. Download your professional PDF!

### 2. Intake Processor (Port 8502)

**Try this:**
```bash
cd ../intake_processor
streamlit run app.py --server.port 8502
```

1. Click "Submit Request"
2. Fill in a test request
3. Submit and see the confirmation
4. Check "Dashboard" to see your submission

### 3. Status Dashboard (Port 8503)

**Try this:**
```bash
cd ../status_dashboard
streamlit run app.py --server.port 8503
```

View live metrics and charts updating in real-time!

### 4. Approval Portal (Port 8504)

**Try this:**
```bash
cd ../approval_portal
streamlit run app.py --server.port 8504
```

Submit an approval request and process it through the workflow.

### 5. Data Exporter (Port 8505)

**Try this:**
```bash
cd ../data_exporter
streamlit run app.py --server.port 8505
```

Export sample data in Excel, CSV, or JSON format.

### 6. Workflow Tester (Port 8506)

**Try this:**
```bash
cd ../workflow_tester
streamlit run app.py --server.port 8506
```

Test automation workflows in safe sandbox mode.

## Docker Quick Start (Recommended for Production)

```bash
# Build and start all tools
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all tools
docker-compose down
```

Access tools at:
- Report Generator: http://localhost:8501
- Intake Processor: http://localhost:8502
- Status Dashboard: http://localhost:8503
- Approval Portal: http://localhost:8504
- Data Exporter: http://localhost:8505
- Workflow Tester: http://localhost:8506

## Next Steps

### Customize Branding

```bash
# Add your logo
cp /path/to/logo.png static/logo.png

# Update colors in .env
PRIMARY_COLOR=#0066CC
SECONDARY_COLOR=#FF6B00
```

### Configure Email Notifications

```bash
# For Gmail
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
```

### Connect Integrations

```bash
# Asana
ASANA_ACCESS_TOKEN=your-token

# Trello
TRELLO_API_KEY=your-key
TRELLO_TOKEN=your-token

# Google Sheets
GOOGLE_CREDENTIALS_FILE=./credentials/google-credentials.json
```

## Common Issues

**Port already in use:**
```bash
# Change port in command
streamlit run app.py --server.port 8507
```

**Can't connect to SMTP:**
- Use app-specific password (not your regular password)
- Enable "Less secure apps" or use OAuth (Gmail)
- Check firewall settings

**Module not found:**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**Permission denied:**
```bash
# Fix permissions
chmod -R 755 .
chmod +x setup.sh
```

## Get Help

- 📖 **Full Documentation:** See `DEPLOYMENT.md`
- 🔧 **Admin Guide:** See `docs/ADMIN_GUIDE.md`
- 🎨 **Branding Guide:** See `docs/BRANDING.md`
- 📹 **Video Tutorials:** See `docs/video_scripts/`
- 💬 **Support:** Contact your automation consultant

## Production Deployment

For production deployment:

1. Review security settings in `.env`
2. Use PostgreSQL instead of SQLite
3. Enable HTTPS with SSL certificates
4. Set up regular backups
5. Configure monitoring
6. Review `DEPLOYMENT.md` for full instructions

## What's Included

✅ 6 production-ready automation tools
✅ Clean, professional interfaces
✅ Mobile-responsive design
✅ Comprehensive documentation
✅ Docker deployment configs
✅ Email templates
✅ Sample data for testing
✅ Video scripts for training
✅ Admin configuration guides

## Success Checklist

- [ ] Setup script completed successfully
- [ ] .env file configured
- [ ] Changed default password
- [ ] Can access at least one tool
- [ ] Login works
- [ ] Sample data loads
- [ ] Can generate a test report
- [ ] Email settings configured (optional)
- [ ] Branding updated (optional)
- [ ] All tools tested

---

**You're ready to go!** 🎉

Start with the Report Generator to create your first professional report, then explore the other tools. Each tool has its own README in the `tools/` directory for detailed feature documentation.

For production deployment and advanced configuration, see `DEPLOYMENT.md`.

Need help? All documentation is in the `docs/` folder, or contact your automation consultant.
