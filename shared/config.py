"""Configuration management for all tools."""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Centralized configuration management."""

    # Application Settings
    APP_NAME = os.getenv("APP_NAME", "Client Automation Tools")
    APP_ENV = os.getenv("APP_ENV", "development")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data.db")

    # Authentication
    ENABLE_AUTH = os.getenv("ENABLE_AUTH", "True").lower() == "true"
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", "3600"))
    DEFAULT_ADMIN_EMAIL = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@example.com")
    DEFAULT_ADMIN_PASSWORD = os.getenv("DEFAULT_ADMIN_PASSWORD", "changeme")

    # Email Configuration
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM = os.getenv("SMTP_FROM", "noreply@example.com")
    SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Automation Tools")
    SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "")

    # Branding
    COMPANY_NAME = os.getenv("COMPANY_NAME", "Your Company")
    COMPANY_LOGO_URL = os.getenv("COMPANY_LOGO_URL", "/static/logo.png")
    PRIMARY_COLOR = os.getenv("PRIMARY_COLOR", "#1f77b4")
    SECONDARY_COLOR = os.getenv("SECONDARY_COLOR", "#ff7f0e")
    THEME = os.getenv("THEME", "light")

    # Report Generator
    REPORT_STORAGE_PATH = Path(os.getenv("REPORT_STORAGE_PATH", "./reports"))
    REPORT_RETENTION_DAYS = int(os.getenv("REPORT_RETENTION_DAYS", "90"))
    MAX_REPORT_SIZE_MB = int(os.getenv("MAX_REPORT_SIZE_MB", "50"))

    # Intake Processor
    INTAKE_STORAGE_PATH = Path(os.getenv("INTAKE_STORAGE_PATH", "./intake_data"))
    MAX_ATTACHMENT_SIZE_MB = int(os.getenv("MAX_ATTACHMENT_SIZE_MB", "25"))
    ALLOWED_FILE_TYPES = os.getenv("ALLOWED_FILE_TYPES", "pdf,docx,xlsx,csv,jpg,png").split(",")

    # Third-party Integrations
    ASANA_ACCESS_TOKEN = os.getenv("ASANA_ACCESS_TOKEN", "")
    ASANA_WORKSPACE_ID = os.getenv("ASANA_WORKSPACE_ID", "")
    TRELLO_API_KEY = os.getenv("TRELLO_API_KEY", "")
    TRELLO_TOKEN = os.getenv("TRELLO_TOKEN", "")
    TRELLO_BOARD_ID = os.getenv("TRELLO_BOARD_ID", "")
    GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "./credentials/google-credentials.json")
    GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")

    # Dashboard Settings
    DASHBOARD_REFRESH_INTERVAL = int(os.getenv("DASHBOARD_REFRESH_INTERVAL", "30"))
    ALERT_EMAIL_RECIPIENTS = os.getenv("ALERT_EMAIL_RECIPIENTS", "").split(",")
    MAX_DATA_POINTS = int(os.getenv("MAX_DATA_POINTS", "1000"))

    # Approval Portal
    APPROVAL_LINK_EXPIRY_HOURS = int(os.getenv("APPROVAL_LINK_EXPIRY_HOURS", "168"))
    APPROVAL_REMINDER_HOURS = int(os.getenv("APPROVAL_REMINDER_HOURS", "48"))
    MAX_APPROVAL_STAGES = int(os.getenv("MAX_APPROVAL_STAGES", "10"))

    # Data Exporter
    EXPORT_STORAGE_PATH = Path(os.getenv("EXPORT_STORAGE_PATH", "./exports"))
    EXPORT_LINK_EXPIRY_HOURS = int(os.getenv("EXPORT_LINK_EXPIRY_HOURS", "72"))
    MAX_EXPORT_SIZE_MB = int(os.getenv("MAX_EXPORT_SIZE_MB", "500"))

    # Workflow Tester
    SANDBOX_MODE = os.getenv("SANDBOX_MODE", "True").lower() == "true"
    TEST_DATA_PATH = Path(os.getenv("TEST_DATA_PATH", "./test_data"))
    MAX_TEST_DURATION_MINUTES = int(os.getenv("MAX_TEST_DURATION_MINUTES", "30"))

    # Redis Cache
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    ENABLE_CACHE = os.getenv("ENABLE_CACHE", "False").lower() == "true"

    # Monitoring
    SENTRY_DSN = os.getenv("SENTRY_DSN", "")
    ENABLE_MONITORING = os.getenv("ENABLE_MONITORING", "False").lower() == "true"

    # Rate Limiting
    RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "True").lower() == "true"
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_PERIOD = int(os.getenv("RATE_LIMIT_PERIOD", "60"))

    # Security
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8501").split(",")
    CORS_ENABLED = os.getenv("CORS_ENABLED", "True").lower() == "true"
    CSRF_PROTECTION = os.getenv("CSRF_PROTECTION", "True").lower() == "true"

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "./logs/app.log")
    LOG_ROTATION = os.getenv("LOG_ROTATION", "10 MB")
    LOG_RETENTION = os.getenv("LOG_RETENTION", "30 days")

    @classmethod
    def ensure_directories(cls):
        """Ensure all required directories exist."""
        directories = [
            cls.REPORT_STORAGE_PATH,
            cls.INTAKE_STORAGE_PATH,
            cls.EXPORT_STORAGE_PATH,
            cls.TEST_DATA_PATH,
            Path("./logs"),
            Path("./credentials"),
            Path("./static"),
            Path("./templates"),
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def validate(cls) -> list[str]:
        """Validate configuration and return list of warnings/errors."""
        warnings = []

        if cls.SECRET_KEY == "dev-secret-key-change-in-production":
            warnings.append("⚠️  Using default SECRET_KEY - change this in production!")

        if cls.DEFAULT_ADMIN_PASSWORD == "changeme":
            warnings.append("⚠️  Using default admin password - change this in production!")

        if not cls.SMTP_USER and not cls.SENDGRID_API_KEY:
            warnings.append("⚠️  No email configuration found - email features will not work")

        if cls.APP_ENV == "production" and cls.DEBUG:
            warnings.append("⚠️  DEBUG is enabled in production environment!")

        return warnings


# Initialize directories on import
Config.ensure_directories()
