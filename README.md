# Client-Facing Automation Tools Suite

A professional suite of automation tools designed for client empowerment and self-service. Each tool features a clean, modern interface and comprehensive documentation suitable for non-technical users.

## 🎯 Overview

This suite includes six production-ready tools that enable clients to automate and manage their workflows independently:

1. **Automated Report Generator** - Generate beautiful, branded PDF reports from multiple data sources
2. **Smart Intake Form Processor** - Automatically process and route form submissions to project management tools
3. **Real-Time Status Dashboard** - Live metrics dashboard with customizable widgets and alerts
4. **Multi-Step Approval Portal** - Manage approval workflows with email notifications and audit trails
5. **Data Export & Handoff Tool** - Client-friendly interface for exporting data in multiple formats
6. **Workflow Testing & Validation Tool** - Test automation workflows safely without affecting live data

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Docker and Docker Compose (recommended for production deployment)
- 2GB RAM minimum
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd clientfacingtools

# Run the setup script
chmod +x setup.sh
./setup.sh

# Or manually:
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
```

### Running Tools Individually

Each tool can be run standalone:

```bash
# Report Generator
cd tools/report_generator
streamlit run app.py

# Intake Processor
cd tools/intake_processor
streamlit run app.py

# Status Dashboard
cd tools/status_dashboard
streamlit run app.py

# Approval Portal
cd tools/approval_portal
streamlit run app.py

# Data Exporter
cd tools/data_exporter
streamlit run app.py

# Workflow Tester
cd tools/workflow_tester
streamlit run app.py
```

### Docker Deployment (Recommended)

```bash
# Run all tools
docker-compose up -d

# Run specific tool
docker-compose up -d report_generator
```

Access tools at:
- Report Generator: http://localhost:8501
- Intake Processor: http://localhost:8502
- Status Dashboard: http://localhost:8503
- Approval Portal: http://localhost:8504
- Data Exporter: http://localhost:8505
- Workflow Tester: http://localhost:8506

## 📚 Documentation

- **[Deployment Guide](DEPLOYMENT.md)** - Detailed deployment instructions for each tool
- **[User Guides](docs/user_guides/)** - Step-by-step guides with screenshots
- **[Admin Configuration Guide](docs/ADMIN_GUIDE.md)** - Customization and configuration
- **[Branding Guide](docs/BRANDING.md)** - Add your client's logos and colors
- **[Video Scripts](docs/video_scripts/)** - Scripts for creating demo videos

## 🎨 Features

### Professional & Client-Ready
- Clean, modern interfaces built with Streamlit
- Mobile-responsive design
- Contextual help and tooltips throughout
- User-friendly error messages (no technical jargon)
- Dark and light theme support

### Secure & Reliable
- Built-in authentication
- Input validation and sanitization
- No exposed credentials
- Audit logging
- Error handling and recovery

### Customizable & Brandable
- Easy logo and color customization
- Configurable templates
- White-label ready
- Multi-client support

## 🛠️ Technology Stack

- **Frontend**: Streamlit, Plotly, Bootstrap
- **Backend**: Python 3.9+, FastAPI (for some components)
- **Data Processing**: Pandas, NumPy
- **PDF Generation**: ReportLab, WeasyPrint
- **Charts**: Plotly, Matplotlib
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Email**: SMTP, SendGrid support
- **Deployment**: Docker, Docker Compose

## 📦 Project Structure

```
clientfacingtools/
├── tools/
│   ├── report_generator/       # Automated Report Generator
│   ├── intake_processor/        # Smart Intake Form Processor
│   ├── status_dashboard/        # Real-Time Status Dashboard
│   ├── approval_portal/         # Multi-Step Approval Portal
│   ├── data_exporter/          # Data Export & Handoff Tool
│   └── workflow_tester/        # Workflow Testing & Validation Tool
├── shared/                      # Shared utilities and components
│   ├── auth/                   # Authentication modules
│   ├── branding/               # Branding templates
│   ├── ui_components/          # Reusable UI components
│   └── utils/                  # Common utilities
├── docs/                        # Documentation
│   ├── user_guides/            # User documentation
│   ├── video_scripts/          # Demo video scripts
│   └── screenshots/            # Documentation screenshots
├── docker/                      # Docker configuration files
├── tests/                       # Test suites
├── demo_data/                   # Sample data for testing
├── docker-compose.yml          # Docker Compose configuration
├── setup.sh                    # Installation script
├── requirements.txt            # Python dependencies
└── .env.example               # Environment variables template
```

## 🔐 Security Considerations

- All tools support authentication (configure in `.env`)
- API keys and credentials stored securely in environment variables
- Input validation on all user inputs
- Rate limiting on API endpoints
- Audit logs for all critical operations
- HTTPS recommended for production deployment

## 🤝 Support & Customization

Each tool is designed to be easily customized for specific client needs:

- Configuration files use simple YAML/JSON formats
- Branding can be changed without code modifications
- Data source connectors are modular and extensible
- Templates are easy to modify

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

Built with modern Python tools and libraries to deliver professional automation solutions.

---

**Need Help?** Check the documentation in the `docs/` folder or contact your automation consultant.
