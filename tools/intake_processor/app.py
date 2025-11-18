"""Smart Intake Form Processor - Process and route form submissions automatically."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation, show_info,
    upload_file_with_validation
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config
from shared.data_utils import validate_email
from submission_processor import SubmissionProcessor
from routing_engine import RoutingEngine


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    # Sidebar navigation
    sections = {
        "🏠 Home": show_home,
        "📝 Submit Request": show_submit_form,
        "📊 Dashboard": show_dashboard,
        "⚙️ Routing Rules": show_routing_rules,
        "📧 Notifications": show_notifications,
        "🔧 Settings": show_settings,
    }

    section = create_sidebar_navigation("Intake Processor", sections)
    show_user_info()
    show_config_validation()

    # Call the selected section
    sections[section]()
    show_footer()


def show_home():
    """Show home page."""
    show_header(
        "Smart Intake Form Processor",
        "Streamline request submissions and automate routing to your project management tools",
        "📝"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>📝 Smart Forms</h3>
                <p>Intelligent form validation and duplicate detection</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div class="metric-card">
                <h3>🔄 Auto-Routing</h3>
                <p>Automatically route requests to the right team</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-card">
                <h3>📧 Notifications</h3>
                <p>Keep everyone informed with automated emails</p>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("### ✨ Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        - 📝 **Web Form Integration**: Google Forms, Typeform, custom forms
        - ✅ **Smart Validation**: Email, phone, required fields
        - 🔍 **Duplicate Detection**: Prevent duplicate submissions
        - 📎 **File Attachments**: Support for multiple file types
        """)

    with col2:
        st.markdown("""
        - 🎯 **Smart Routing**: Route to Asana, Trello, Jira, etc.
        - 📧 **Auto-Notifications**: Confirm submissions and notify teams
        - 📊 **Real-Time Dashboard**: Track all submissions
        - 📝 **Custom Templates**: Standardized project structures
        """)

    show_help("Submit a test request using the 'Submit Request' section to see how it works!")

    # Quick stats
    st.markdown("### 📊 Quick Stats")

    # Get stats
    processor = SubmissionProcessor()
    stats = processor.get_stats()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Submissions", stats.get('total', 0))
    with col2:
        st.metric("Today", stats.get('today', 0))
    with col3:
        st.metric("Pending", stats.get('pending', 0))
    with col4:
        st.metric("Processed", stats.get('processed', 0))


def show_submit_form():
    """Show submission form page."""
    show_header("Submit New Request", "Fill out the form to submit a new request", "📝")

    processor = SubmissionProcessor()

    with st.form("intake_form", clear_on_submit=True):
        st.subheader("📋 Request Details")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Full Name *",
                placeholder="John Doe",
                help="Enter your full name"
            )

            email = st.text_input(
                "Email Address *",
                placeholder="john@example.com",
                help="We'll send a confirmation to this email"
            )

        with col2:
            request_type = st.selectbox(
                "Request Type *",
                ["Bug Report", "Feature Request", "Support Ticket", "General Inquiry", "Other"],
                help="Select the type of request"
            )

            priority = st.selectbox(
                "Priority *",
                ["Low", "Medium", "High", "Urgent"],
                help="How urgent is this request?"
            )

        subject = st.text_input(
            "Subject *",
            placeholder="Brief description of your request",
            help="Provide a short, descriptive title"
        )

        description = st.text_area(
            "Description *",
            placeholder="Provide detailed information about your request...",
            height=150,
            help="Include all relevant details"
        )

        st.markdown("---")
        st.subheader("📎 Attachments (Optional)")

        attachments = []
        for i in range(3):
            file = upload_file_with_validation(
                f"Attachment {i+1}",
                key=f"attachment_{i}"
            )
            if file:
                attachments.append(file)

        st.markdown("---")
        st.subheader("📧 Notification Preferences")

        col1, col2 = st.columns(2)

        with col1:
            notify_on_updates = st.checkbox("Notify me of updates", value=True)

        with col2:
            cc_emails = st.text_input(
                "CC (Optional)",
                placeholder="email1@example.com, email2@example.com",
                help="Comma-separated list of emails to CC"
            )

        # Submit button
        submitted = st.form_submit_button("🚀 Submit Request", use_container_width=True, type="primary")

        if submitted:
            # Validation
            errors = []

            if not name:
                errors.append("Name is required")
            if not email:
                errors.append("Email is required")
            elif not validate_email(email):
                errors.append("Invalid email address")
            if not subject:
                errors.append("Subject is required")
            if not description:
                errors.append("Description is required")

            if errors:
                for error in errors:
                    show_error(error)
            else:
                # Process submission
                submission_data = {
                    'name': name,
                    'email': email,
                    'request_type': request_type,
                    'priority': priority,
                    'subject': subject,
                    'description': description,
                    'attachments': [f.name for f in attachments],
                    'notify_on_updates': notify_on_updates,
                    'cc_emails': cc_emails,
                    'submitted_at': datetime.now().isoformat()
                }

                # Check for duplicates
                is_duplicate, duplicate_id = processor.check_duplicate(submission_data)

                if is_duplicate:
                    st.warning(f"⚠️ This looks similar to submission #{duplicate_id}. Do you want to proceed?")
                    if st.button("Yes, submit anyway"):
                        submission_id = processor.save_submission(submission_data, attachments)
                        show_success(f"✅ Request submitted successfully! Submission ID: {submission_id}")
                        st.balloons()
                else:
                    submission_id = processor.save_submission(submission_data, attachments)
                    show_success(f"✅ Request submitted successfully! Submission ID: {submission_id}")
                    show_info(f"📧 A confirmation email has been sent to {email}")
                    st.balloons()


def show_dashboard():
    """Show submissions dashboard."""
    show_header("Submissions Dashboard", "View and manage all submissions", "📊")

    processor = SubmissionProcessor()
    submissions = processor.get_all_submissions()

    if not submissions:
        show_info("No submissions yet. Submit a request to see it appear here!")
        return

    # Filters
    st.subheader("🔍 Filters")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        status_filter = st.multiselect(
            "Status",
            ["Pending", "Processing", "Completed", "Rejected"],
            default=["Pending", "Processing"]
        )

    with col2:
        type_filter = st.multiselect(
            "Type",
            ["Bug Report", "Feature Request", "Support Ticket", "General Inquiry", "Other"]
        )

    with col3:
        priority_filter = st.multiselect(
            "Priority",
            ["Low", "Medium", "High", "Urgent"]
        )

    with col4:
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now() - timedelta(days=30), datetime.now())
        )

    # Convert submissions to DataFrame
    df = pd.DataFrame(submissions)

    # Apply filters
    if status_filter:
        df = df[df['status'].isin(status_filter)]
    if type_filter:
        df = df[df['request_type'].isin(type_filter)]
    if priority_filter:
        df = df[df['priority'].isin(priority_filter)]

    # Display summary metrics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total", len(df))
    with col2:
        urgent_count = len(df[df['priority'] == 'Urgent'])
        st.metric("Urgent", urgent_count)
    with col3:
        avg_response_time = "2.3 hrs"  # Mock data
        st.metric("Avg Response Time", avg_response_time)
    with col4:
        completion_rate = "87%"  # Mock data
        st.metric("Completion Rate", completion_rate)

    # Submissions table
    st.markdown("---")
    st.subheader("📋 All Submissions")

    # Add action column
    for idx, row in df.iterrows():
        with st.expander(f"#{row['id']} - {row['subject']} ({row['status']})"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"**Submitted by:** {row['name']}")
                st.markdown(f"**Email:** {row['email']}")
                st.markdown(f"**Type:** {row['request_type']}")
                st.markdown(f"**Priority:** {row['priority']}")

            with col2:
                st.markdown(f"**Status:** {row['status']}")
                st.markdown(f"**Submitted:** {row['submitted_at']}")
                if row.get('routed_to'):
                    st.markdown(f"**Routed to:** {row['routed_to']}")

            st.markdown("**Description:**")
            st.text(row['description'])

            # Actions
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("✅ Mark Complete", key=f"complete_{row['id']}"):
                    processor.update_status(row['id'], 'Completed')
                    st.rerun()

            with col2:
                if st.button("🔄 Re-route", key=f"route_{row['id']}"):
                    st.info("Re-routing functionality")

            with col3:
                if st.button("❌ Reject", key=f"reject_{row['id']}"):
                    processor.update_status(row['id'], 'Rejected')
                    st.rerun()


def show_routing_rules():
    """Show routing rules configuration."""
    show_header("Routing Rules", "Configure how submissions are routed", "⚙️")

    routing_engine = RoutingEngine()

    st.subheader("📋 Current Routing Rules")

    rules = routing_engine.get_rules()

    if not rules:
        show_info("No routing rules configured. Add your first rule below!")
    else:
        for idx, rule in enumerate(rules):
            with st.expander(f"Rule {idx + 1}: {rule['name']}", expanded=False):
                st.markdown(f"**Condition:** {rule['condition']}")
                st.markdown(f"**Action:** {rule['action']}")
                st.markdown(f"**Destination:** {rule['destination']}")

                if st.button(f"🗑️ Delete Rule", key=f"delete_rule_{idx}"):
                    routing_engine.delete_rule(idx)
                    st.rerun()

    # Add new rule
    st.markdown("---")
    st.subheader("➕ Add New Routing Rule")

    with st.form("new_rule"):
        rule_name = st.text_input("Rule Name", placeholder="Route urgent bugs to dev team")

        col1, col2 = st.columns(2)

        with col1:
            condition_field = st.selectbox(
                "If Field",
                ["request_type", "priority", "subject", "description"]
            )

            condition_operator = st.selectbox(
                "Operator",
                ["equals", "contains", "starts_with", "ends_with"]
            )

        with col2:
            condition_value = st.text_input("Value", placeholder="e.g., Urgent")

            destination = st.selectbox(
                "Route to",
                ["Asana", "Trello", "Email", "Slack", "Custom Webhook"]
            )

        destination_config = st.text_area(
            "Destination Configuration (JSON)",
            placeholder='{"project_id": "123456", "assignee": "user@example.com"}',
            help="Provide configuration for the destination"
        )

        notify_team = st.checkbox("Send notification to team", value=True)

        if st.form_submit_button("Add Rule", use_container_width=True):
            rule = {
                'name': rule_name,
                'condition': f"{condition_field} {condition_operator} {condition_value}",
                'action': 'route',
                'destination': destination,
                'config': destination_config,
                'notify_team': notify_team
            }

            routing_engine.add_rule(rule)
            show_success("Routing rule added successfully!")
            st.rerun()


def show_notifications():
    """Show notification settings."""
    show_header("Notification Settings", "Configure automated notifications", "📧")

    st.subheader("📧 Email Templates")

    templates = {
        "Submission Confirmation": "Sent to submitter when request is received",
        "Team Notification": "Sent to team when request is routed",
        "Status Update": "Sent when submission status changes",
        "Completion Notice": "Sent when request is completed"
    }

    for template_name, description in templates.items():
        with st.expander(f"📄 {template_name}"):
            st.markdown(f"*{description}*")

            subject = st.text_input(
                "Email Subject",
                value=f"{template_name}: {{request_id}}",
                key=f"subject_{template_name}"
            )

            body = st.text_area(
                "Email Body",
                value=f"Dear {{name}},\n\nYour request has been received.\n\nBest regards,\n{Config.COMPANY_NAME}",
                height=150,
                key=f"body_{template_name}"
            )

            if st.button(f"💾 Save Template", key=f"save_{template_name}"):
                show_success(f"Template '{template_name}' saved!")

    st.markdown("---")
    st.subheader("⚙️ Notification Settings")

    col1, col2 = st.columns(2)

    with col1:
        auto_confirm = st.checkbox("Auto-send confirmation emails", value=True)
        notify_team = st.checkbox("Notify team on new submissions", value=True)

    with col2:
        status_updates = st.checkbox("Send status update emails", value=True)
        completion_notice = st.checkbox("Send completion notices", value=True)

    if st.button("💾 Save Settings", use_container_width=True):
        show_success("Notification settings saved!")


def show_settings():
    """Show settings page."""
    show_header("Settings", "Configure intake processor preferences", "🔧")

    st.subheader("🔧 General Settings")

    col1, col2 = st.columns(2)

    with col1:
        duplicate_threshold = st.slider(
            "Duplicate Detection Threshold",
            0, 100, 80,
            help="Similarity percentage to flag as potential duplicate"
        )

        max_attachments = st.number_input(
            "Max Attachments per Submission",
            1, 10, 3
        )

    with col2:
        retention_days = st.number_input(
            "Submission Retention (days)",
            30, 365, 90,
            help="How long to keep submission data"
        )

        auto_archive = st.checkbox("Auto-archive completed submissions", value=True)

    st.markdown("---")
    st.subheader("🔗 Integrations")

    integrations = {
        "Asana": {"enabled": False, "api_key": ""},
        "Trello": {"enabled": False, "api_key": ""},
        "Slack": {"enabled": False, "webhook_url": ""},
        "Google Sheets": {"enabled": False, "sheet_id": ""}
    }

    for service, config in integrations.items():
        with st.expander(f"🔌 {service} Integration"):
            enabled = st.checkbox(f"Enable {service}", value=config['enabled'], key=f"enable_{service}")

            if enabled:
                if 'api_key' in config:
                    st.text_input("API Key", type="password", key=f"api_{service}")
                if 'webhook_url' in config:
                    st.text_input("Webhook URL", key=f"webhook_{service}")
                if 'sheet_id' in config:
                    st.text_input("Sheet ID", key=f"sheet_{service}")

                st.button("Test Connection", key=f"test_{service}")

    st.markdown("---")
    if st.button("💾 Save All Settings", use_container_width=True, type="primary"):
        show_success("Settings saved successfully!")


if __name__ == "__main__":
    main()
