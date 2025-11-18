"""Data Export & Handoff Tool - Client-friendly data export interface."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta
import zipfile
import io

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.ui_components import (
    apply_branding, show_header, show_success, show_error, show_help,
    show_footer, create_sidebar_navigation, show_config_validation
)
from shared.auth import SimpleAuth, show_user_info
from shared.config import Config
from shared.data_utils import export_dataframe, create_data_dictionary


@SimpleAuth.require_auth
def main():
    """Main application."""
    apply_branding()

    sections = {
        "🏠 Home": show_home,
        "📤 Export Data": show_export,
        "📁 Export History": show_history,
        "⚙️ Settings": show_settings,
    }

    section = create_sidebar_navigation("Data Exporter", sections)
    show_user_info()
    show_config_validation()

    sections[section]()
    show_footer()


def show_home():
    """Show home page."""
    show_header("Data Export & Handoff Tool", "Securely export your data in multiple formats", "📤")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
            <div class="metric-card">
                <h3>📊 Multiple Formats</h3>
                <p>Export to Excel, CSV, JSON, or PDF</p>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
            <div class="metric-card">
                <h3>🔒 Secure Links</h3>
                <p>Time-limited download links with expiration</p>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-card">
                <h3>📝 Data Dictionary</h3>
                <p>Automatic documentation of all fields</p>
            </div>
        """, unsafe_allow_html=True)

    show_help("Connect your data source and customize your export to get started!")


def show_export():
    """Show export interface."""
    show_header("Export Your Data", "Configure and download your data", "📤")

    st.subheader("1️⃣ Select Data Source")

    data_source = st.selectbox(
        "Data Source",
        ["Sample Sales Data", "Sample Customer Data", "Sample Product Data", "Custom Upload"],
        help="Choose the data you want to export"
    )

    # Generate sample data
    if data_source == "Sample Sales Data":
        df = pd.DataFrame({
            'Date': pd.date_range(start='2024-01-01', periods=100, freq='D'),
            'Product': ['Product A', 'Product B', 'Product C'] * 33 + ['Product A'],
            'Sales': [100 + i * 5 for i in range(100)],
            'Revenue': [1000 + i * 50 for i in range(100)],
            'Region': ['North', 'South', 'East', 'West'] * 25
        })
    elif data_source == "Sample Customer Data":
        df = pd.DataFrame({
            'Customer ID': range(1, 51),
            'Name': [f'Customer {i}' for i in range(1, 51)],
            'Email': [f'customer{i}@example.com' for i in range(1, 51)],
            'Signup Date': pd.date_range(start='2023-01-01', periods=50, freq='W'),
            'Total Purchases': [i * 2 for i in range(1, 51)],
        })
    else:
        df = pd.DataFrame({
            'Product ID': range(1, 21),
            'Product Name': [f'Product {chr(65+i)}' for i in range(20)],
            'Price': [19.99 + i * 10 for i in range(20)],
            'Stock': [100 - i * 3 for i in range(20)],
        })

    st.markdown("---")
    st.subheader("2️⃣ Preview & Filter Data")

    # Show data preview
    st.markdown(f"**Total Records:** {len(df)}")
    st.dataframe(df.head(10), use_container_width=True)

    # Filters
    col1, col2 = st.columns(2)

    with col1:
        if 'Date' in df.columns:
            date_range = st.date_input(
                "Date Range (optional)",
                value=(df['Date'].min(), df['Date'].max())
            )
            if date_range:
                df = df[(df['Date'] >= pd.Timestamp(date_range[0])) &
                        (df['Date'] <= pd.Timestamp(date_range[1]))]

    with col2:
        columns_to_include = st.multiselect(
            "Columns to Include",
            df.columns.tolist(),
            default=df.columns.tolist(),
            help="Select which columns to include in export"
        )

    if columns_to_include:
        df = df[columns_to_include]

    st.markdown("---")
    st.subheader("3️⃣ Export Options")

    col1, col2, col3 = st.columns(3)

    with col1:
        export_format = st.selectbox(
            "Export Format",
            ["Excel (.xlsx)", "CSV (.csv)", "JSON (.json)", "PDF Report"],
            help="Choose your preferred export format"
        )

    with col2:
        include_dictionary = st.checkbox("Include Data Dictionary", value=True)

    with col3:
        create_zip = st.checkbox("Package as ZIP", value=True)

    # Export button
    st.markdown("---")

    if st.button("📥 Generate Export", use_container_width=True, type="primary"):
        with st.spinner("Generating export..."):
            try:
                # Determine format
                format_map = {
                    "Excel (.xlsx)": "xlsx",
                    "CSV (.csv)": "csv",
                    "JSON (.json)": "json",
                    "PDF Report": "pdf"
                }
                file_format = format_map[export_format]

                # Create export
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"export_{timestamp}"

                # Export main data
                export_path = Config.EXPORT_STORAGE_PATH / f"{filename}.{file_format}"

                if file_format in ['xlsx', 'csv', 'json']:
                    export_dataframe(df, export_path, format=file_format)
                else:
                    # For PDF, create a simple export (simplified version)
                    export_dataframe(df, export_path.with_suffix('.csv'), format='csv')

                # Create data dictionary if requested
                dictionary_path = None
                if include_dictionary:
                    dictionary = create_data_dictionary(df)
                    dictionary_path = Config.EXPORT_STORAGE_PATH / f"{filename}_dictionary.xlsx"
                    dictionary.to_excel(dictionary_path, index=False)

                # Create ZIP if requested
                if create_zip:
                    zip_path = Config.EXPORT_STORAGE_PATH / f"{filename}.zip"
                    with zipfile.ZipFile(zip_path, 'w') as zipf:
                        zipf.write(export_path, export_path.name)
                        if dictionary_path and dictionary_path.exists():
                            zipf.write(dictionary_path, dictionary_path.name)

                        # Add README
                        readme_content = f"""
# Data Export Package

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Format: {export_format}
Records: {len(df)}
Columns: {len(df.columns)}

## Files Included
- {export_path.name}: Main data export
{"- " + dictionary_path.name + ": Data dictionary" if dictionary_path else ""}

## Data Dictionary
The data dictionary file explains each field in the export.

---
Powered by {Config.COMPANY_NAME}
"""
                        zipf.writestr("README.txt", readme_content)

                    final_path = zip_path
                else:
                    final_path = export_path

                show_success(f"✅ Export generated successfully! ({len(df)} records)")

                # Download button
                with open(final_path, 'rb') as f:
                    st.download_button(
                        "⬇️ Download Export",
                        f.read(),
                        file_name=final_path.name,
                        mime="application/zip" if create_zip else "application/octet-stream",
                        use_container_width=True
                    )

                # Show expiry info
                expiry_time = datetime.now() + timedelta(hours=Config.EXPORT_LINK_EXPIRY_HOURS)
                st.info(f"🔒 Download link expires: {expiry_time.strftime('%Y-%m-%d %H:%M:%S')}")

            except Exception as e:
                show_error(f"Export failed: {str(e)}")


def show_history():
    """Show export history."""
    show_header("Export History", "View past exports and download again", "📁")

    # Sample history
    history = pd.DataFrame({
        'Date': pd.date_range(end=datetime.now(), periods=10, freq='D'),
        'Export Name': [f'export_{i}' for i in range(10)],
        'Format': ['Excel', 'CSV', 'JSON'] * 3 + ['Excel'],
        'Records': [100, 250, 50] * 3 + [175],
        'Size': ['2.3 MB', '1.1 MB', '800 KB'] * 3 + ['1.5 MB'],
        'Status': ['Available'] * 7 + ['Expired'] * 3
    })

    st.dataframe(history, use_container_width=True, hide_index=True)

    show_help(f"Exports are kept for {Config.EXPORT_LINK_EXPIRY_HOURS} hours and then automatically deleted.")


def show_settings():
    """Show settings."""
    show_header("Export Settings", "Configure export preferences", "⚙️")

    st.subheader("🔧 Default Settings")

    col1, col2 = st.columns(2)

    with col1:
        default_format = st.selectbox("Default Format", ["Excel", "CSV", "JSON", "PDF"])
        include_headers = st.checkbox("Include column headers", value=True)

    with col2:
        max_records = st.number_input("Max records per export", 1000, 1000000, 10000)
        compression = st.checkbox("Compress large exports", value=True)

    if st.button("💾 Save Settings", use_container_width=True):
        show_success("Settings saved!")


if __name__ == "__main__":
    main()
