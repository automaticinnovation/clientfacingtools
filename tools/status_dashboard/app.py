"""Real-Time Status Dashboard - Live metrics and KPIs from multiple data sources."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    sections = {
        "📊 Dashboard": show_dashboard,
        "⚙️ Configure": show_configure,
        "📈 Templates": show_templates,
        "🔔 Alerts": show_alerts,
    }

    section = create_sidebar_navigation("Status Dashboard", sections)
    show_user_info()
    show_config_validation()

    sections[section]()
    show_footer()


def show_dashboard():
    """Show main dashboard."""
    show_header("Real-Time Status Dashboard", "Live metrics and KPIs", "📊")

    # Auto-refresh
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown(f"**Last updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    with col2:
        auto_refresh = st.checkbox("Auto-refresh", value=True)
    with col3:
        refresh_interval = st.selectbox("Interval", [5, 10, 30, 60], index=1)

    if auto_refresh:
        time.sleep(1)
        st.rerun()

    # Key Metrics Row
    st.subheader("📊 Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Sales", "$125,430", "+12%", delta_color="normal")
    with col2:
        st.metric("Active Users", "3,542", "+5%", delta_color="normal")
    with col3:
        st.metric("Response Time", "234ms", "-8%", delta_color="inverse")
    with col4:
        st.metric("Success Rate", "98.7%", "+0.3%", delta_color="normal")

    # Charts Row 1
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Sales Trend (Last 30 Days)")
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        sales = [3000 + i * 50 + (i % 7) * 200 for i in range(30)]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates, y=sales,
            mode='lines+markers',
            name='Daily Sales',
            line=dict(color=Config.PRIMARY_COLOR, width=3),
            fill='tozeroy'
        ))
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🎯 Performance by Category")
        categories = ['Electronics', 'Clothing', 'Food', 'Toys', 'Books']
        values = [35, 25, 20, 12, 8]

        fig = go.Figure(data=[go.Pie(labels=categories, values=values)])
        fig.update_traces(marker=dict(colors=px.colors.qualitative.Set3))
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    # Charts Row 2
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("👥 User Activity")
        hours = list(range(24))
        activity = [50 + (h % 8) * 20 + (h // 8) * 30 for h in hours]

        fig = go.Figure(data=[go.Bar(x=hours, y=activity, marker_color=Config.SECONDARY_COLOR)])
        fig.update_layout(
            xaxis_title="Hour of Day",
            yaxis_title="Active Users",
            height=300,
            margin=dict(l=0, r=0, t=0, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("⚡ System Health")
        metrics = ['CPU', 'Memory', 'Disk', 'Network']
        current = [45, 67, 32, 28]
        threshold = [80, 80, 80, 80]

        fig = go.Figure()
        fig.add_trace(go.Bar(name='Current', x=metrics, y=current, marker_color=Config.PRIMARY_COLOR))
        fig.add_trace(go.Scatter(name='Threshold', x=metrics, y=threshold, mode='lines+markers',
                                 line=dict(color='red', dash='dash')))
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    # Alerts Section
    st.markdown("---")
    st.subheader("🔔 Active Alerts")

    alerts = [
        {"level": "warning", "message": "CPU usage above 70% for server-2", "time": "5 min ago"},
        {"level": "info", "message": "Scheduled maintenance at 2:00 AM", "time": "1 hour ago"},
    ]

    for alert in alerts:
        icon = "⚠️" if alert["level"] == "warning" else "ℹ️"
        st.warning(f"{icon} {alert['message']} ({alert['time']})") if alert["level"] == "warning" else st.info(f"{icon} {alert['message']} ({alert['time']})")


def show_configure():
    """Show configuration page."""
    show_header("Configure Dashboard", "Customize widgets and data sources", "⚙️")

    st.subheader("📊 Widget Configuration")

    with st.form("add_widget"):
        col1, col2 = st.columns(2)

        with col1:
            widget_name = st.text_input("Widget Name")
            widget_type = st.selectbox("Type", ["KPI", "Chart", "Table", "Gauge"])

        with col2:
            data_source = st.selectbox("Data Source", ["Sales Data", "User Analytics", "System Metrics"])
            refresh_rate = st.number_input("Refresh Rate (seconds)", 5, 300, 30)

        metric_field = st.text_input("Metric Field", placeholder="e.g., total_sales, active_users")

        if st.form_submit_button("Add Widget"):
            show_success(f"Widget '{widget_name}' added successfully!")

    st.markdown("---")
    st.subheader("🔗 Data Source Connections")

    sources = ["API Endpoint", "Database", "Google Sheets", "CSV File"]
    for source in sources:
        with st.expander(f"🔌 {source}"):
            st.text_input("Connection String", key=f"conn_{source}")
            st.button("Test Connection", key=f"test_{source}")


def show_templates():
    """Show dashboard templates."""
    show_header("Dashboard Templates", "Pre-built dashboard layouts", "📈")

    templates = [
        {"name": "Sales Dashboard", "widgets": 6, "description": "Track sales metrics and revenue"},
        {"name": "Operations Dashboard", "widgets": 8, "description": "Monitor operations and efficiency"},
        {"name": "Support Dashboard", "widgets": 5, "description": "Customer support metrics"},
    ]

    for template in templates:
        with st.expander(f"📊 {template['name']}"):
            st.markdown(f"**Description:** {template['description']}")
            st.markdown(f"**Widgets:** {template['widgets']}")
            if st.button(f"Use Template", key=f"use_{template['name']}"):
                show_success(f"Applied {template['name']}!")


def show_alerts():
    """Show alerts configuration."""
    show_header("Alert Configuration", "Set up automated alerts", "🔔")

    st.subheader("➕ Create New Alert")

    with st.form("new_alert"):
        alert_name = st.text_input("Alert Name")
        metric = st.selectbox("Metric to Monitor", ["Sales", "Users", "Response Time", "Error Rate"])
        condition = st.selectbox("Condition", ["Greater than", "Less than", "Equals"])
        threshold = st.number_input("Threshold Value")
        notification = st.multiselect("Notify Via", ["Email", "Slack", "SMS"])

        if st.form_submit_button("Create Alert"):
            show_success(f"Alert '{alert_name}' created!")


if __name__ == "__main__":
    main()
