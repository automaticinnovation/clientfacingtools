#!/bin/bash

# Client-Facing Automation Tools - Setup Script
# This script sets up the environment and verifies all requirements

set -e  # Exit on error

echo "================================================"
echo "Client-Facing Automation Tools - Setup"
echo "================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${NC}ℹ${NC} $1"
}

# Check Python version
echo "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

    if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
        print_success "Python $PYTHON_VERSION detected"
    else
        print_error "Python 3.9 or higher is required (found $PYTHON_VERSION)"
        exit 1
    fi
else
    print_error "Python 3 is not installed"
    exit 1
fi

# Check pip
echo ""
echo "Checking pip..."
if command -v pip3 &> /dev/null || command -v pip &> /dev/null; then
    print_success "pip is installed"
else
    print_error "pip is not installed"
    exit 1
fi

# Create virtual environment if it doesn't exist
echo ""
echo "Setting up virtual environment..."
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet
print_success "pip upgraded"

# Install requirements
echo ""
echo "Installing dependencies..."
print_info "This may take a few minutes..."
pip install -r requirements.txt --quiet
print_success "Dependencies installed"

# Create .env file if it doesn't exist
echo ""
echo "Setting up environment configuration..."
if [ ! -f ".env" ]; then
    print_info "Creating .env file from template..."
    cp .env.example .env

    # Generate random secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/your-secret-key-change-this-in-production/$SECRET_KEY/" .env
    else
        # Linux
        sed -i "s/your-secret-key-change-this-in-production/$SECRET_KEY/" .env
    fi

    print_success ".env file created"
    print_warning "Please edit .env file with your specific configuration"
else
    print_warning ".env file already exists"
fi

# Create required directories
echo ""
echo "Creating required directories..."
directories=(
    "reports"
    "reports/data_sources"
    "intake_data"
    "exports"
    "test_data"
    "logs"
    "credentials"
    "static"
    "templates"
    "templates/email"
)

for dir in "${directories[@]}"; do
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        print_success "Created directory: $dir"
    else
        print_info "Directory already exists: $dir"
    fi
done

# Create sample logo if it doesn't exist
echo ""
echo "Setting up branding assets..."
if [ ! -f "static/logo.png" ]; then
    print_info "Sample logo not found - you can add your logo at static/logo.png"
else
    print_success "Logo found at static/logo.png"
fi

# Verify configuration
echo ""
echo "Verifying configuration..."
python3 -c "from shared.config import Config; warnings = Config.validate(); print('\n'.join(warnings))" 2>&1 | while read line; do
    if [[ $line == *"⚠️"* ]]; then
        print_warning "$line"
    fi
done
print_success "Configuration verified"

# Test imports
echo ""
echo "Testing imports..."
python3 -c "
import streamlit
import pandas
import plotly
import reportlab
import sqlalchemy
from loguru import logger
print('All core dependencies imported successfully')
" && print_success "All dependencies working correctly"

# Create sample data
echo ""
echo "Creating sample data..."
python3 -c "
import pandas as pd
from pathlib import Path

# Create sample sales data
sales_data = pd.DataFrame({
    'Date': pd.date_range(start='2024-01-01', periods=30, freq='D'),
    'Product': ['Product A', 'Product B', 'Product C'] * 10,
    'Sales': [100 + i * 5 for i in range(30)],
    'Revenue': [1000 + i * 50 for i in range(30)],
})
sales_data.to_csv('test_data/sample_sales.csv', index=False)

# Create sample customer data
customer_data = pd.DataFrame({
    'Customer ID': range(1, 51),
    'Name': [f'Customer {i}' for i in range(1, 51)],
    'Email': [f'customer{i}@example.com' for i in range(1, 51)],
})
customer_data.to_csv('test_data/sample_customers.csv', index=False)

print('Sample data created successfully')
" && print_success "Sample data created in test_data/"

# Print summary
echo ""
echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo ""
echo "Next Steps:"
echo ""
echo "1. Edit your .env file with your configuration:"
echo "   nano .env"
echo ""
echo "2. Update these important settings:"
echo "   - DEFAULT_ADMIN_PASSWORD (change from 'changeme')"
echo "   - SMTP_* settings (for email functionality)"
echo "   - COMPANY_NAME and brand colors"
echo ""
echo "3. Run individual tools:"
echo "   cd tools/report_generator && streamlit run app.py"
echo "   cd tools/intake_processor && streamlit run app.py"
echo "   cd tools/status_dashboard && streamlit run app.py"
echo "   cd tools/approval_portal && streamlit run app.py"
echo "   cd tools/data_exporter && streamlit run app.py"
echo "   cd tools/workflow_tester && streamlit run app.py"
echo ""
echo "4. Or run all tools with Docker:"
echo "   docker-compose up -d"
echo ""
echo "For detailed deployment instructions, see DEPLOYMENT.md"
echo ""
print_success "Setup completed successfully!"
echo ""
