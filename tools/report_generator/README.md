# Automated Report Generator

Generate professional, branded PDF reports from multiple data sources with customizable templates and automated delivery.

## Features

- **Multi-format Output**: PDF, Excel, CSV, and interactive HTML
- **Data Source Integration**: CSV, Excel, Google Sheets, databases, APIs
- **Rich Visualizations**: Charts, graphs, tables, and KPIs
- **Custom Templates**: Match your brand identity
- **Email Delivery**: Automated report distribution
- **Recurring Reports**: Schedule daily, weekly, or monthly reports
- **Preview Mode**: Review reports before finalizing
- **Interactive HTML**: Drill-down capability for detailed analysis

## Quick Start

### Installation

```bash
cd tools/report_generator
pip install -r ../../requirements.txt
```

### Running the Tool

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`.

## Usage Guide

### 1. Add Data Sources

1. Navigate to **Data Sources** in the sidebar
2. Click **Add New Data Source**
3. Choose source type (CSV, Excel, Google Sheets, etc.)
4. Upload or configure your data source
5. Preview the data to ensure it loaded correctly

### 2. Create a Report

1. Navigate to **Create Report**
2. Enter a report name
3. Select one or more data sources
4. Choose what to include:
   - Executive summary
   - Charts and visualizations
   - Data tables
   - Trend analysis
5. Customize branding (header, footer, colors)
6. Click **Preview Report** to review
7. Click **Generate Report** to create the final version

### 3. Download or Email

- **Download**: Click the download button to save locally
- **Email**: Enter recipient addresses and click "Send via Email"

### 4. Use Templates

1. Navigate to **Templates**
2. Choose from pre-built templates:
   - Executive Summary
   - Detailed Analysis
   - Simple Report
3. Or create your own custom template

## Configuration

### Branding

Customize the look and feel in **Settings**:

- Company name
- Logo (upload image file)
- Primary and secondary colors
- Default header and footer text

### Email Settings

Configure SMTP settings for email delivery:

```
SMTP Host: smtp.gmail.com
SMTP Port: 587
SMTP Username: your-email@example.com
SMTP Password: your-app-password
```

### Report Defaults

- Default output format (PDF, Excel, CSV, HTML)
- Report retention period
- Maximum report size
- Auto-cleanup preferences

## Sample Data

The tool includes sample data sources for testing:

- **Sales Data**: Sample sales transactions
- **Customer Data**: Sample customer information
- **Product Data**: Sample product catalog

Add these through **Data Sources → Sample Data**.

## File Locations

- Reports: `./reports/`
- Data Sources: `./reports/data_sources/`
- Templates: `./templates/`

## Tips

💡 **Start with Sample Data**: Add sample data sources to familiarize yourself with the tool before connecting real data.

💡 **Preview First**: Always preview reports before generating final versions to save time.

💡 **Use Templates**: Templates ensure consistent formatting across all reports.

💡 **Schedule Reports**: Set up recurring reports to automate your workflow.

## Troubleshooting

**Reports not generating?**
- Check that data sources are properly loaded
- Verify file permissions for the reports directory
- Review the logs for error messages

**Email not sending?**
- Verify SMTP settings in configuration
- Check that your email provider allows SMTP access
- Use app-specific passwords for Gmail

**Charts not displaying?**
- Ensure data has numeric columns for charts
- Check that chart configuration matches data structure

## Support

Need help? Check the documentation or contact your automation consultant.
