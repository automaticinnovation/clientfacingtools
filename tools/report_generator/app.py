"""Automated Report Generator - Generate professional PDF reports from multiple data sources."""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation, show_info
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config
from report_engine import ReportEngine
from data_sources import DataSourceManager
import pandas as pd
from datetime import datetime


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    # Sidebar navigation
    sections = {
        "🏠 Home": show_home,
        "📊 Create Report": show_create_report,
        "📁 Data Sources": show_data_sources,
        "🎨 Templates": show_templates,
        "📜 Report History": show_history,
        "⚙️ Settings": show_settings,
    }

    section = create_sidebar_navigation("Report Generator", sections)
    show_user_info()
    show_config_validation()

    # Call the selected section
    sections[section]()
    show_footer()


def show_home():
    """Show home page."""
    show_header(
        "Automated Report Generator",
        "Create beautiful, professional reports from your data sources",
        "📊"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>📄 Quick Reports</h3>
                <p>Generate reports in minutes with pre-built templates</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div class="metric-card">
                <h3>🎨 Customizable</h3>
                <p>Add your branding, colors, and custom layouts</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-card">
                <h3>📧 Auto-Delivery</h3>
                <p>Schedule reports and email them automatically</p>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("### ✨ Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        - 📊 **Multiple Data Sources**: CSV, Excel, databases, APIs, Google Sheets
        - 📈 **Rich Visualizations**: Charts, graphs, tables, and KPIs
        - 🎨 **Custom Templates**: Match your brand identity
        - 📱 **Interactive HTML**: Drill-down capability for detailed analysis
        """)

    with col2:
        st.markdown("""
        - 📧 **Email Delivery**: Send reports automatically
        - 🔄 **Recurring Reports**: Daily, weekly, monthly schedules
        - 💾 **Multiple Formats**: PDF, Excel, CSV exports
        - 👀 **Preview Mode**: Review before finalizing
        """)

    show_help("Start by adding a data source in the 'Data Sources' section, then create your first report!")

    # Quick stats
    st.markdown("### 📊 Quick Stats")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Reports Generated", st.session_state.get('total_reports', 0))
    with col2:
        st.metric("Data Sources", len(st.session_state.get('data_sources', [])))
    with col3:
        st.metric("Templates", len(st.session_state.get('templates', [])) + 3)  # +3 for default templates
    with col4:
        st.metric("Scheduled Reports", st.session_state.get('scheduled_reports', 0))


def show_create_report():
    """Show report creation page."""
    show_header("Create New Report", "Generate a professional report from your data", "📊")

    # Initialize report engine
    engine = ReportEngine()

    # Report Configuration
    st.subheader("📋 Report Configuration")

    col1, col2 = st.columns(2)

    with col1:
        report_name = st.text_input(
            "Report Name",
            placeholder="Monthly Sales Report",
            help="Give your report a descriptive name"
        )

    with col2:
        report_type = st.selectbox(
            "Report Type",
            ["Custom", "Sales Summary", "Performance Dashboard", "Data Analysis"],
            help="Choose a template or create a custom report"
        )

    # Data Source Selection
    st.subheader("📊 Data Sources")
    show_help("Select one or more data sources to include in your report")

    data_source_manager = DataSourceManager()
    available_sources = data_source_manager.list_sources()

    if not available_sources:
        show_info("No data sources configured. Go to the 'Data Sources' section to add one.")
    else:
        selected_sources = st.multiselect(
            "Select Data Sources",
            available_sources,
            help="You can combine data from multiple sources"
        )

        if selected_sources:
            # Preview data
            with st.expander("👀 Preview Data", expanded=True):
                for source in selected_sources:
                    st.markdown(f"**{source}**")
                    data = data_source_manager.load_source(source)
                    st.dataframe(data.head(10), use_container_width=True)

    # Report Content
    st.subheader("📝 Report Content")

    col1, col2 = st.columns(2)

    with col1:
        include_summary = st.checkbox("Include Executive Summary", value=True)
        include_charts = st.checkbox("Include Charts", value=True)
        include_tables = st.checkbox("Include Data Tables", value=True)

    with col2:
        include_trends = st.checkbox("Include Trend Analysis", value=False)
        include_comparisons = st.checkbox("Include Comparisons", value=False)
        include_recommendations = st.checkbox("Include Recommendations", value=False)

    # Customization
    st.subheader("🎨 Customization")

    col1, col2, col3 = st.columns(3)

    with col1:
        header_text = st.text_input("Header Text", value=Config.COMPANY_NAME)

    with col2:
        footer_text = st.text_input("Footer Text", value="Confidential")

    with col3:
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now(), datetime.now()),
            help="Filter data by date range"
        )

    # Chart Configuration
    if include_charts:
        with st.expander("📈 Chart Configuration"):
            chart_type = st.multiselect(
                "Chart Types",
                ["Bar Chart", "Line Chart", "Pie Chart", "Scatter Plot", "Area Chart"],
                default=["Bar Chart"]
            )

            chart_color = st.color_picker("Chart Color", Config.PRIMARY_COLOR)

    # Preview and Generate
    st.markdown("---")
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("👀 Preview Report", use_container_width=True):
            if not report_name:
                show_error("Please enter a report name")
            elif not selected_sources:
                show_error("Please select at least one data source")
            else:
                with st.spinner("Generating preview..."):
                    # Generate preview
                    show_success("Preview generated! (Demo mode)")
                    st.info("Preview functionality will display an interactive HTML version here")

    with col2:
        output_format = st.selectbox("Output Format", ["PDF", "Excel", "CSV", "HTML"])

    with col3:
        if st.button("📄 Generate Report", use_container_width=True, type="primary"):
            if not report_name:
                show_error("Please enter a report name")
            elif not selected_sources:
                show_error("Please select at least one data source")
            else:
                with st.spinner("Generating report..."):
                    try:
                        # Generate report
                        report_path = engine.generate_report(
                            name=report_name,
                            sources=selected_sources,
                            format=output_format.lower(),
                            options={
                                'include_summary': include_summary,
                                'include_charts': include_charts,
                                'include_tables': include_tables,
                                'header_text': header_text,
                                'footer_text': footer_text,
                            }
                        )

                        show_success(f"Report generated successfully! Saved to: {report_path}")

                        # Update stats
                        st.session_state['total_reports'] = st.session_state.get('total_reports', 0) + 1

                        # Download button
                        with open(report_path, 'rb') as f:
                            st.download_button(
                                "⬇️ Download Report",
                                f.read(),
                                file_name=Path(report_path).name,
                                mime="application/pdf" if output_format == "PDF" else "application/octet-stream",
                                use_container_width=True
                            )
                    except Exception as e:
                        show_error(f"Error generating report: {str(e)}")

    # Email Delivery
    st.markdown("---")
    st.subheader("📧 Email Delivery (Optional)")

    col1, col2 = st.columns(2)

    with col1:
        email_recipients = st.text_area(
            "Recipients",
            placeholder="email1@example.com\nemail2@example.com",
            help="Enter one email address per line"
        )

    with col2:
        email_subject = st.text_input("Email Subject", value=f"{report_name} - {datetime.now().strftime('%Y-%m-%d')}")
        email_message = st.text_area("Message", placeholder="Please find the attached report...")

        if st.button("📧 Send Report via Email", use_container_width=True):
            if not email_recipients:
                show_error("Please enter at least one recipient email address")
            else:
                recipients = [e.strip() for e in email_recipients.split('\n') if e.strip()]
                show_success(f"Report will be sent to {len(recipients)} recipient(s)")
                st.info("Email delivery is configured in demo mode")


def show_data_sources():
    """Show data sources management page."""
    show_header("Data Sources", "Manage your data connections", "📁")

    data_source_manager = DataSourceManager()

    # Add new data source
    with st.expander("➕ Add New Data Source", expanded=True):
        source_name = st.text_input("Source Name", placeholder="Sales Data")

        source_type = st.selectbox(
            "Source Type",
            ["CSV File", "Excel File", "Google Sheets", "Database", "API", "Sample Data"]
        )

        if source_type == "CSV File":
            uploaded_file = st.file_uploader("Upload CSV File", type=['csv'])
            if uploaded_file and st.button("Add Source"):
                data_source_manager.add_csv_source(source_name, uploaded_file)
                show_success(f"Data source '{source_name}' added successfully!")
                st.rerun()

        elif source_type == "Excel File":
            uploaded_file = st.file_uploader("Upload Excel File", type=['xlsx', 'xls'])
            sheet_name = st.text_input("Sheet Name (optional)", placeholder="Sheet1")
            if uploaded_file and st.button("Add Source"):
                data_source_manager.add_excel_source(source_name, uploaded_file, sheet_name)
                show_success(f"Data source '{source_name}' added successfully!")
                st.rerun()

        elif source_type == "Sample Data":
            sample_type = st.selectbox("Sample Data Type", ["Sales Data", "Customer Data", "Product Data"])
            if st.button("Add Source"):
                data_source_manager.add_sample_source(source_name, sample_type)
                show_success(f"Sample data source '{source_name}' added successfully!")
                st.rerun()

        else:
            st.info(f"{source_type} integration coming soon!")

    # List existing data sources
    st.markdown("---")
    st.subheader("📋 Configured Data Sources")

    sources = data_source_manager.list_sources()

    if not sources:
        show_info("No data sources configured yet. Add one above to get started!")
    else:
        for source in sources:
            with st.expander(f"📊 {source}", expanded=False):
                try:
                    data = data_source_manager.load_source(source)
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Rows", len(data))
                    with col2:
                        st.metric("Columns", len(data.columns))
                    with col3:
                        st.metric("Size", f"{data.memory_usage(deep=True).sum() / 1024:.1f} KB")

                    st.dataframe(data.head(10), use_container_width=True)

                    if st.button(f"🗑️ Delete {source}", key=f"delete_{source}"):
                        data_source_manager.delete_source(source)
                        show_success(f"Data source '{source}' deleted")
                        st.rerun()

                except Exception as e:
                    show_error(f"Error loading source: {str(e)}")


def show_templates():
    """Show report templates page."""
    show_header("Report Templates", "Customize your report designs", "🎨")

    st.markdown("### 📐 Available Templates")

    # Default templates
    templates = [
        {
            "name": "Executive Summary",
            "description": "High-level overview with key metrics and trends",
            "includes": ["Summary", "KPIs", "Charts", "Recommendations"]
        },
        {
            "name": "Detailed Analysis",
            "description": "Comprehensive analysis with data tables and visualizations",
            "includes": ["Summary", "Charts", "Tables", "Trends", "Appendix"]
        },
        {
            "name": "Simple Report",
            "description": "Clean and straightforward report with essential information",
            "includes": ["Summary", "Tables"]
        }
    ]

    for template in templates:
        with st.expander(f"📄 {template['name']}", expanded=False):
            st.markdown(f"**Description:** {template['description']}")
            st.markdown(f"**Includes:** {', '.join(template['includes'])}")

            col1, col2 = st.columns(2)
            with col1:
                st.button(f"Use Template", key=f"use_{template['name']}")
            with col2:
                st.button(f"Preview", key=f"preview_{template['name']}")

    # Custom template creation
    st.markdown("---")
    st.markdown("### ➕ Create Custom Template")

    with st.form("custom_template"):
        template_name = st.text_input("Template Name")
        template_description = st.text_area("Description")

        st.markdown("**Sections to Include:**")
        col1, col2 = st.columns(2)

        with col1:
            include_cover = st.checkbox("Cover Page", value=True)
            include_toc = st.checkbox("Table of Contents", value=True)
            include_summary = st.checkbox("Executive Summary", value=True)

        with col2:
            include_charts = st.checkbox("Charts & Graphs", value=True)
            include_tables = st.checkbox("Data Tables", value=True)
            include_appendix = st.checkbox("Appendix", value=False)

        if st.form_submit_button("Create Template"):
            show_success(f"Template '{template_name}' created successfully!")


def show_history():
    """Show report history page."""
    show_header("Report History", "View and manage generated reports", "📜")

    # Sample history data
    history_data = pd.DataFrame({
        'Date': pd.date_range(end=datetime.now(), periods=10, freq='D'),
        'Report Name': [f'Report {i}' for i in range(1, 11)],
        'Type': ['Sales Summary', 'Data Analysis', 'Performance'] * 3 + ['Custom'],
        'Format': ['PDF', 'Excel', 'PDF'] * 3 + ['CSV'],
        'Status': ['Completed'] * 10
    })

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        date_filter = st.date_input("Filter by Date")

    with col2:
        type_filter = st.multiselect("Filter by Type", history_data['Type'].unique())

    with col3:
        format_filter = st.multiselect("Filter by Format", history_data['Format'].unique())

    # Display history
    st.dataframe(history_data, use_container_width=True, hide_index=True)

    # Bulk actions
    st.markdown("---")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.button("📧 Resend Selected", use_container_width=True)
    with col2:
        st.button("⬇️ Download Selected", use_container_width=True)
    with col3:
        st.button("🗑️ Delete Selected", use_container_width=True)


def show_settings():
    """Show settings page."""
    show_header("Settings", "Configure report generation preferences", "⚙️")

    st.subheader("🎨 Branding")

    col1, col2 = st.columns(2)

    with col1:
        company_name = st.text_input("Company Name", value=Config.COMPANY_NAME)
        primary_color = st.color_picker("Primary Color", Config.PRIMARY_COLOR)

    with col2:
        logo_file = st.file_uploader("Company Logo", type=['png', 'jpg', 'jpeg'])
        secondary_color = st.color_picker("Secondary Color", Config.SECONDARY_COLOR)

    st.markdown("---")
    st.subheader("📧 Email Settings")

    col1, col2 = st.columns(2)

    with col1:
        smtp_host = st.text_input("SMTP Host", value=Config.SMTP_HOST)
        smtp_user = st.text_input("SMTP Username", value=Config.SMTP_USER)

    with col2:
        smtp_port = st.number_input("SMTP Port", value=Config.SMTP_PORT)
        smtp_password = st.text_input("SMTP Password", type="password")

    st.markdown("---")
    st.subheader("📊 Report Defaults")

    col1, col2 = st.columns(2)

    with col1:
        default_format = st.selectbox("Default Output Format", ["PDF", "Excel", "CSV", "HTML"])
        retention_days = st.number_input("Report Retention (days)", value=Config.REPORT_RETENTION_DAYS)

    with col2:
        max_size = st.number_input("Max Report Size (MB)", value=Config.MAX_REPORT_SIZE_MB)
        auto_cleanup = st.checkbox("Auto-cleanup old reports", value=True)

    st.markdown("---")
    if st.button("💾 Save Settings", use_container_width=True, type="primary"):
        show_success("Settings saved successfully!")


if __name__ == "__main__":
    # Initialize session state
    if 'data_sources' not in st.session_state:
        st.session_state['data_sources'] = []
    if 'total_reports' not in st.session_state:
        st.session_state['total_reports'] = 0

    main()
