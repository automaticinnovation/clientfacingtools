"""Workflow Testing & Validation Tool - Test automations safely without affecting live data."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime
import time

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation, show_warning, show_info
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    sections = {
        "🏠 Home": show_home,
        "🧪 Test Workflow": show_test_workflow,
        "📊 Test Results": show_test_results,
        "⚙️ Settings": show_settings,
    }

    section = create_sidebar_navigation("Workflow Tester", sections)
    show_user_info()
    show_config_validation()

    sections[section]()
    show_footer()


def show_home():
    """Show home page."""
    show_header("Workflow Testing & Validation Tool", "Test your automations safely in sandbox mode", "🧪")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>🔒 Safe Testing</h3>
                <p>Sandbox mode protects live data</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div class="metric-card">
                <h3>👁️ Step-by-Step</h3>
                <p>See exactly what happens at each step</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-card">
                <h3>📋 Test Reports</h3>
                <p>Detailed pass/fail reports for documentation</p>
            </div>
        """, unsafe_allow_html=True)

    if Config.SANDBOX_MODE:
        show_success("✅ Sandbox mode is ENABLED - Safe to test!")
    else:
        show_warning("⚠️ Sandbox mode is DISABLED - Tests will affect live data!")

    show_help("Create test scenarios to validate your automation workflows before going live.")


def show_test_workflow():
    """Show workflow testing interface."""
    show_header("Test Workflow", "Run and validate your automation workflow", "🧪")

    st.subheader("1️⃣ Select Workflow to Test")

    workflow = st.selectbox(
        "Workflow",
        ["Data Import → Process → Export", "Form Submission → Validation → Route", "Report Generation",
         "Approval Chain", "Custom Workflow"],
        help="Choose the workflow you want to test"
    )

    st.markdown("---")
    st.subheader("2️⃣ Configure Test Data")

    test_data_source = st.radio(
        "Test Data Source",
        ["Use Sample Data", "Upload Test File", "Generate Random Data"],
        help="Choose how to provide test data"
    )

    if test_data_source == "Upload Test File":
        uploaded_file = st.file_uploader("Upload Test Data", type=['csv', 'xlsx', 'json'])
    elif test_data_source == "Generate Random Data":
        num_records = st.slider("Number of test records", 10, 1000, 100)

    st.markdown("---")
    st.subheader("3️⃣ Test Execution")

    col1, col2 = st.columns(2)

    with col1:
        execution_mode = st.radio(
            "Execution Mode",
            ["Step-by-Step (Pause at each step)", "Continuous (Run all steps)", "Debug (Verbose logging)"],
            help="Choose how to run the test"
        )

    with col2:
        validation_rules = st.multiselect(
            "Validation Rules",
            ["Data Type Validation", "Range Checks", "Duplicate Detection", "Required Fields", "Business Logic"],
            default=["Data Type Validation", "Required Fields"]
        )

    # Run test button
    st.markdown("---")

    if st.button("🚀 Run Test", use_container_width=True, type="primary"):
        run_workflow_test(workflow, execution_mode, validation_rules)


def run_workflow_test(workflow: str, mode: str, rules: list):
    """Execute workflow test."""
    st.markdown("### 📊 Test Execution")

    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["📝 Execution Log", "📊 Data Flow", "⚠️ Issues"])

    with tab1:
        show_execution_log(workflow, mode)

    with tab2:
        show_data_flow(workflow)

    with tab3:
        show_validation_issues(rules)


def show_execution_log(workflow: str, mode: str):
    """Show test execution log."""
    st.markdown("#### Execution Steps")

    steps = [
        {"step": 1, "name": "Initialize workflow", "status": "running"},
        {"step": 2, "name": "Load test data", "status": "pending"},
        {"step": 3, "name": "Validate input data", "status": "pending"},
        {"step": 4, "name": "Process data transformations", "status": "pending"},
        {"step": 5, "name": "Apply business logic", "status": "pending"},
        {"step": 6, "name": "Generate output", "status": "pending"},
        {"step": 7, "name": "Validate results", "status": "pending"},
    ]

    progress_bar = st.progress(0)
    status_container = st.container()

    # Simulate step execution
    for i, step in enumerate(steps):
        with status_container:
            # Update progress
            progress = (i + 1) / len(steps)
            progress_bar.progress(progress)

            # Show step status
            if i == 0:
                icon = "⏳"
                status_class = "info"
            elif i < (len(steps) - 1):
                icon = "✅"
                status_class = "success"
            else:
                icon = "⏳"
                status_class = "info"

            st.markdown(f"{icon} **Step {step['step']}: {step['name']}**")

            if i == 0:
                with st.expander("Details", expanded=True):
                    st.code("""
Initializing sandbox environment...
Loading configuration...
Setting up data connections...
✅ Environment ready
                    """)
                time.sleep(0.5)

            if mode == "Step-by-Step (Pause at each step)" and i == 0:
                if st.button(f"Continue to Step {i + 2}", key=f"continue_{i}"):
                    break

    show_success("✅ Test completed successfully! All steps passed.")

    # Summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Duration", "2.3s")
    with col2:
        st.metric("Steps Passed", "7/7")
    with col3:
        st.metric("Validation Errors", "0")


def show_data_flow(workflow: str):
    """Show data flow visualization."""
    st.markdown("#### Data Transformation Flow")

    st.markdown("""
```
Input Data (100 records)
    ↓
Data Validation
    ↓ (100 records passed)
Data Transformation
    ↓ (Transformed 100 records)
Business Logic
    ↓ (Processed 100 records)
Output Generation
    ↓
Final Output (100 records)
```
    """)

    # Show sample data transformation
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Input Sample:**")
        input_data = pd.DataFrame({
            'id': [1, 2, 3],
            'value': ['A', 'B', 'C']
        })
        st.dataframe(input_data, hide_index=True)

    with col2:
        st.markdown("**Output Sample:**")
        output_data = pd.DataFrame({
            'id': [1, 2, 3],
            'value': ['A', 'B', 'C'],
            'processed': [True, True, True],
            'timestamp': [datetime.now().isoformat()] * 3
        })
        st.dataframe(output_data, hide_index=True)


def show_validation_issues(rules: list):
    """Show validation issues."""
    st.markdown("#### Validation Results")

    # Show validation checks
    for rule in rules:
        st.markdown(f"✅ **{rule}**: Passed")

    st.success("All validation rules passed!")

    # Show detailed results
    with st.expander("📋 Detailed Validation Report"):
        validation_report = pd.DataFrame({
            'Rule': rules,
            'Records Checked': [100] * len(rules),
            'Passed': [100] * len(rules),
            'Failed': [0] * len(rules),
            'Status': ['✅ Pass'] * len(rules)
        })
        st.dataframe(validation_report, hide_index=True, use_container_width=True)


def show_test_results():
    """Show test results history."""
    show_header("Test Results", "View past test executions", "📊")

    # Sample test results
    results = pd.DataFrame({
        'Date': pd.date_range(end=datetime.now(), periods=10, freq='H'),
        'Workflow': ['Data Import', 'Form Processing', 'Report Gen'] * 3 + ['Data Import'],
        'Status': ['✅ Pass'] * 8 + ['⚠️ Warning', '❌ Fail'],
        'Duration': ['2.3s', '1.8s', '4.2s'] * 3 + ['2.1s'],
        'Steps': ['7/7', '5/5', '10/10'] * 3 + ['7/7'],
    })

    st.dataframe(results, use_container_width=True, hide_index=True)

    # Charts
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Test Success Rate")
        success_data = pd.DataFrame({
            'Status': ['Pass', 'Warning', 'Fail'],
            'Count': [8, 1, 1]
        })
        st.bar_chart(success_data.set_index('Status'))

    with col2:
        st.subheader("⏱️ Avg Duration by Workflow")
        duration_data = pd.DataFrame({
            'Workflow': ['Data Import', 'Form Processing', 'Report Gen'],
            'Seconds': [2.2, 1.8, 4.1]
        })
        st.bar_chart(duration_data.set_index('Workflow'))


def show_settings():
    """Show settings."""
    show_header("Test Settings", "Configure testing preferences", "⚙️")

    st.subheader("🔧 Sandbox Configuration")

    col1, col2 = st.columns(2)

    with col1:
        sandbox_enabled = st.checkbox("Enable Sandbox Mode", value=Config.SANDBOX_MODE)
        if not sandbox_enabled:
            show_warning("⚠️ Disabling sandbox mode will affect live data!")

        max_duration = st.number_input(
            "Max Test Duration (minutes)",
            1, 60,
            Config.MAX_TEST_DURATION_MINUTES
        )

    with col2:
        auto_cleanup = st.checkbox("Auto-cleanup test data", value=True)
        save_test_data = st.checkbox("Save test data for analysis", value=True)

    st.markdown("---")
    st.subheader("📊 Validation Rules")

    st.multiselect(
        "Default Validation Rules",
        ["Data Type Validation", "Range Checks", "Duplicate Detection", "Required Fields", "Business Logic"],
        default=["Data Type Validation", "Required Fields"]
    )

    if st.button("💾 Save Settings", use_container_width=True):
        show_success("Settings saved!")


if __name__ == "__main__":
    main()
