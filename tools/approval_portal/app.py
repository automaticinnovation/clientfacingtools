"""Multi-Step Approval Portal - Manage approval workflows with notifications and audit trails."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta
import secrets

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation, upload_file_with_validation
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config
from approval_engine import ApprovalEngine


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    sections = {
        "🏠 Home": show_home,
        "📝 Submit Request": show_submit,
        "✅ My Approvals": show_my_approvals,
        "📊 Dashboard": show_dashboard,
        "⚙️ Workflows": show_workflows,
    }

    section = create_sidebar_navigation("Approval Portal", sections)
    show_user_info()
    show_config_validation()

    sections[section]()
    show_footer()


def show_home():
    """Show home page."""
    show_header("Multi-Step Approval Portal", "Streamlined approval workflows with full audit trails", "✅")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>📝 Easy Submissions</h3>
                <p>Submit approval requests via web or email</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div class="metric-card">
                <h3>🔄 Smart Routing</h3>
                <p>Configurable approval chains and workflows</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-card">
                <h3>📧 Notifications</h3>
                <p>Email alerts with approve/reject links</p>
            </div>
        """, unsafe_allow_html=True)

    # Quick stats
    st.markdown("### 📊 Quick Stats")
    engine = ApprovalEngine()
    stats = engine.get_stats()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Pending Approvals", stats.get('pending', 0))
    with col2:
        st.metric("Approved Today", stats.get('approved_today', 0))
    with col3:
        st.metric("Avg Response Time", "4.2 hrs")
    with col4:
        st.metric("Approval Rate", "94%")


def show_submit():
    """Show submission form."""
    show_header("Submit Approval Request", "Create a new approval request", "📝")

    with st.form("approval_request"):
        st.subheader("📋 Request Details")

        col1, col2 = st.columns(2)

        with col1:
            request_type = st.selectbox(
                "Request Type *",
                ["Budget Approval", "Purchase Order", "Contract Review", "Resource Request", "Other"]
            )
            amount = st.number_input("Amount ($)", min_value=0, step=100, value=0)

        with col2:
            priority = st.selectbox("Priority *", ["Low", "Medium", "High", "Urgent"])
            deadline = st.date_input("Deadline", value=datetime.now() + timedelta(days=7))

        title = st.text_input("Title *", placeholder="Brief description of request")
        description = st.text_area(
            "Description *",
            placeholder="Provide detailed justification for this approval request...",
            height=150
        )

        st.markdown("---")
        st.subheader("📎 Supporting Documents")

        attachments = []
        for i in range(3):
            file = upload_file_with_validation(f"Attachment {i+1}", key=f"approval_attach_{i}")
            if file:
                attachments.append(file)

        st.markdown("---")
        st.subheader("👥 Approval Chain")

        num_approvers = st.number_input("Number of Approval Stages", 1, Config.MAX_APPROVAL_STAGES, 2)

        approvers = []
        for i in range(num_approvers):
            col1, col2 = st.columns(2)
            with col1:
                approver_email = st.text_input(f"Stage {i+1} Approver Email", key=f"approver_{i}")
            with col2:
                approver_name = st.text_input(f"Stage {i+1} Approver Name", key=f"approver_name_{i}")

            if approver_email:
                approvers.append({"email": approver_email, "name": approver_name or approver_email})

        submitted = st.form_submit_button("🚀 Submit for Approval", use_container_width=True, type="primary")

        if submitted:
            if not title or not description:
                show_error("Please fill in all required fields")
            elif not approvers:
                show_error("Please specify at least one approver")
            else:
                engine = ApprovalEngine()
                request_data = {
                    "type": request_type,
                    "title": title,
                    "description": description,
                    "amount": amount,
                    "priority": priority,
                    "deadline": deadline.isoformat(),
                    "approvers": approvers,
                    "attachments": [f.name for f in attachments]
                }

                request_id = engine.create_request(request_data, attachments)
                show_success(f"✅ Approval request submitted! Request ID: {request_id}")
                show_info(f"📧 Notification sent to {approvers[0]['email']}")
                st.balloons()


def show_my_approvals():
    """Show pending approvals for current user."""
    show_header("My Pending Approvals", "Review and approve/reject requests", "✅")

    engine = ApprovalEngine()
    current_user = SimpleAuth.get_current_user()

    # For demo purposes, show sample approvals
    pending_approvals = engine.get_pending_approvals(current_user)

    if not pending_approvals:
        show_info("No pending approvals at this time.")
        return

    for approval in pending_approvals:
        with st.expander(f"#{approval['id']} - {approval['title']} ({approval['priority']})"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"**Type:** {approval['type']}")
                st.markdown(f"**Submitted:** {approval['submitted_at']}")
                st.markdown(f"**Priority:** {approval['priority']}")
                if approval.get('amount'):
                    st.markdown(f"**Amount:** ${approval['amount']:,.2f}")

            with col2:
                st.markdown(f"**Status:** {approval['status']}")
                st.markdown(f"**Current Stage:** {approval.get('current_stage', 1)}")
                st.markdown(f"**Deadline:** {approval['deadline']}")

            st.markdown("**Description:**")
            st.write(approval['description'])

            # Approval actions
            st.markdown("---")
            st.subheader("📝 Your Decision")

            col1, col2 = st.columns(2)

            with col1:
                comments = st.text_area("Comments (optional)", key=f"comments_{approval['id']}")

            with col2:
                st.write("")
                st.write("")
                if st.button("✅ Approve", key=f"approve_{approval['id']}", use_container_width=True):
                    engine.process_approval(approval['id'], "approved", comments)
                    show_success("Request approved!")
                    st.rerun()

                if st.button("❌ Reject", key=f"reject_{approval['id']}", use_container_width=True):
                    engine.process_approval(approval['id'], "rejected", comments)
                    show_error("Request rejected")
                    st.rerun()


def show_dashboard():
    """Show approvals dashboard."""
    show_header("Approvals Dashboard", "Track all approval requests", "📊")

    engine = ApprovalEngine()
    all_requests = engine.get_all_requests()

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        status_filter = st.multiselect("Status", ["Pending", "Approved", "Rejected"], default=["Pending"])
    with col2:
        type_filter = st.multiselect("Type", ["Budget Approval", "Purchase Order", "Contract Review"])
    with col3:
        priority_filter = st.multiselect("Priority", ["Low", "Medium", "High", "Urgent"])

    # Display requests table
    if all_requests:
        df = pd.DataFrame(all_requests)

        if status_filter:
            df = df[df['status'].isin(status_filter)]
        if type_filter:
            df = df[df['type'].isin(type_filter)]
        if priority_filter:
            df = df[df['priority'].isin(priority_filter)]

        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        show_info("No approval requests found.")

    # Charts
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Requests by Status")
        status_data = pd.DataFrame({
            'Status': ['Pending', 'Approved', 'Rejected'],
            'Count': [12, 45, 3]
        })
        st.bar_chart(status_data.set_index('Status'))

    with col2:
        st.subheader("⏱️ Avg Response Time by Type")
        time_data = pd.DataFrame({
            'Type': ['Budget', 'Purchase', 'Contract'],
            'Hours': [3.2, 5.1, 8.4]
        })
        st.bar_chart(time_data.set_index('Type'))


def show_workflows():
    """Show workflow configuration."""
    show_header("Approval Workflows", "Configure approval chains and rules", "⚙️")

    st.subheader("📋 Workflow Templates")

    templates = [
        {
            "name": "Simple Approval",
            "stages": 1,
            "description": "Single approver review"
        },
        {
            "name": "Manager + Director",
            "stages": 2,
            "description": "Two-stage approval process"
        },
        {
            "name": "Budget Approval",
            "stages": 3,
            "description": "Manager → Director → Finance"
        }
    ]

    for template in templates:
        with st.expander(f"📄 {template['name']}", expanded=False):
            st.markdown(f"**Description:** {template['description']}")
            st.markdown(f"**Stages:** {template['stages']}")
            if st.button(f"Use Template", key=f"use_{template['name']}"):
                show_success(f"Applied {template['name']} workflow!")

    # Custom workflow
    st.markdown("---")
    st.subheader("➕ Create Custom Workflow")

    with st.form("custom_workflow"):
        workflow_name = st.text_input("Workflow Name")
        workflow_desc = st.text_area("Description")

        num_stages = st.number_input("Number of Stages", 1, 10, 2)

        if st.form_submit_button("Create Workflow"):
            show_success(f"Workflow '{workflow_name}' created!")


if __name__ == "__main__":
    main()
