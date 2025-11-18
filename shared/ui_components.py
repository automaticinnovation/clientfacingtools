"""Reusable UI components for consistent design across all tools."""
import streamlit as st
from typing import Optional, Callable, Any
from shared.config import Config


def apply_branding():
    """Apply consistent branding across all tools."""
    st.set_page_config(
        page_title=Config.COMPANY_NAME,
        page_icon="🔧",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for branding
    st.markdown(f"""
        <style>
        :root {{
            --primary-color: {Config.PRIMARY_COLOR};
            --secondary-color: {Config.SECONDARY_COLOR};
        }}

        .main-header {{
            background: linear-gradient(90deg, {Config.PRIMARY_COLOR} 0%, {Config.SECONDARY_COLOR} 100%);
            padding: 1.5rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}

        .main-header h1 {{
            margin: 0;
            color: white !important;
            font-size: 2rem;
        }}

        .main-header p {{
            margin: 0.5rem 0 0 0;
            color: rgba(255, 255, 255, 0.9);
        }}

        .info-card {{
            background-color: #f0f7ff;
            border-left: 4px solid {Config.PRIMARY_COLOR};
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}

        .success-card {{
            background-color: #f0fdf4;
            border-left: 4px solid #22c55e;
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}

        .warning-card {{
            background-color: #fffbeb;
            border-left: 4px solid #f59e0b;
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}

        .error-card {{
            background-color: #fef2f2;
            border-left: 4px solid #ef4444;
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }}

        .metric-card {{
            background: white;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            border-left: 4px solid {Config.PRIMARY_COLOR};
        }}

        .stButton>button {{
            background-color: {Config.PRIMARY_COLOR};
            color: white;
            border-radius: 5px;
            padding: 0.5rem 2rem;
            border: none;
            font-weight: 500;
            transition: all 0.3s ease;
        }}

        .stButton>button:hover {{
            background-color: {Config.SECONDARY_COLOR};
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }}

        .help-tooltip {{
            background-color: #f3f4f6;
            border-radius: 5px;
            padding: 0.75rem;
            margin: 0.5rem 0;
            font-size: 0.9rem;
            border-left: 3px solid {Config.SECONDARY_COLOR};
        }}

        .footer {{
            text-align: center;
            padding: 2rem;
            color: #6b7280;
            border-top: 1px solid #e5e7eb;
            margin-top: 3rem;
        }}

        /* Mobile responsive */
        @media (max-width: 768px) {{
            .main-header h1 {{
                font-size: 1.5rem;
            }}
        }}
        </style>
    """, unsafe_allow_html=True)


def show_header(title: str, description: str, icon: str = "🔧"):
    """Display a branded header."""
    st.markdown(f"""
        <div class="main-header">
            <h1>{icon} {title}</h1>
            <p>{description}</p>
        </div>
    """, unsafe_allow_html=True)


def show_info(message: str):
    """Display an info message."""
    st.markdown(f"""
        <div class="info-card">
            ℹ️ {message}
        </div>
    """, unsafe_allow_html=True)


def show_success(message: str):
    """Display a success message."""
    st.markdown(f"""
        <div class="success-card">
            ✅ {message}
        </div>
    """, unsafe_allow_html=True)


def show_warning(message: str):
    """Display a warning message."""
    st.markdown(f"""
        <div class="warning-card">
            ⚠️ {message}
        </div>
    """, unsafe_allow_html=True)


def show_error(message: str):
    """Display an error message."""
    st.markdown(f"""
        <div class="error-card">
            ❌ {message}
        </div>
    """, unsafe_allow_html=True)


def show_help(message: str):
    """Display a help tooltip."""
    st.markdown(f"""
        <div class="help-tooltip">
            💡 <strong>Tip:</strong> {message}
        </div>
    """, unsafe_allow_html=True)


def show_footer():
    """Display a branded footer."""
    st.markdown(f"""
        <div class="footer">
            <p>Powered by {Config.COMPANY_NAME} | Need help? Contact your automation consultant</p>
        </div>
    """, unsafe_allow_html=True)


def show_metric_card(label: str, value: str, delta: Optional[str] = None,
                     help_text: Optional[str] = None):
    """Display a metric in a styled card."""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(label=label, value=value, delta=delta, help=help_text)


def confirm_action(message: str, key: str) -> bool:
    """Show a confirmation dialog for important actions."""
    with st.expander("⚠️ Confirm Action", expanded=False):
        st.warning(message)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Yes, proceed", key=f"{key}_yes", use_container_width=True):
                return True
        with col2:
            if st.button("❌ Cancel", key=f"{key}_no", use_container_width=True):
                return False
    return False


def create_sidebar_navigation(tool_name: str, sections: dict[str, Callable]):
    """Create a consistent sidebar navigation."""
    with st.sidebar:
        # Logo
        if Config.COMPANY_LOGO_URL:
            try:
                st.image(Config.COMPANY_LOGO_URL, use_column_width=True)
            except:
                st.title(Config.COMPANY_NAME)
        else:
            st.title(Config.COMPANY_NAME)

        st.markdown("---")
        st.subheader(f"📱 {tool_name}")
        st.markdown("---")

        # Navigation
        section = st.radio("Navigation", list(sections.keys()), label_visibility="collapsed")

        st.markdown("---")

        # Help section
        with st.expander("ℹ️ Help & Support"):
            st.markdown("""
                **Need Assistance?**

                - Click the 💡 icons for helpful tips
                - Hover over field labels for details
                - Contact your automation consultant

                **Quick Links:**
                - [User Guide](#)
                - [Video Tutorials](#)
                - [FAQ](#)
            """)

        # System status (optional)
        if Config.DEBUG:
            with st.expander("🔧 System Info"):
                st.text(f"Environment: {Config.APP_ENV}")
                st.text(f"Debug Mode: {Config.DEBUG}")

    return section


def show_loading(message: str = "Processing..."):
    """Show a loading spinner with message."""
    return st.spinner(message)


def upload_file_with_validation(
    label: str,
    allowed_types: Optional[list[str]] = None,
    max_size_mb: Optional[int] = None,
    help_text: Optional[str] = None,
    key: Optional[str] = None
):
    """File uploader with built-in validation."""
    if allowed_types is None:
        allowed_types = Config.ALLOWED_FILE_TYPES

    if max_size_mb is None:
        max_size_mb = Config.MAX_ATTACHMENT_SIZE_MB

    uploaded_file = st.file_uploader(
        label,
        type=allowed_types,
        help=help_text or f"Maximum file size: {max_size_mb}MB. Allowed types: {', '.join(allowed_types)}",
        key=key
    )

    if uploaded_file:
        # Validate file size
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > max_size_mb:
            show_error(f"File size ({file_size_mb:.2f}MB) exceeds maximum allowed size ({max_size_mb}MB)")
            return None

        # Validate file type
        file_extension = uploaded_file.name.split('.')[-1].lower()
        if file_extension not in allowed_types:
            show_error(f"File type '.{file_extension}' is not allowed. Allowed types: {', '.join(allowed_types)}")
            return None

        return uploaded_file

    return None


def show_progress_bar(current: int, total: int, label: str = "Progress"):
    """Display a progress bar with percentage."""
    progress = current / total if total > 0 else 0
    st.progress(progress, text=f"{label}: {current}/{total} ({progress*100:.1f}%)")


def create_two_column_layout():
    """Create a standard two-column layout."""
    return st.columns(2)


def create_three_column_layout():
    """Create a standard three-column layout."""
    return st.columns(3)


def show_data_preview(data: Any, title: str = "Data Preview", max_rows: int = 10):
    """Show a collapsible data preview."""
    with st.expander(f"👀 {title}", expanded=False):
        if hasattr(data, 'head'):
            # DataFrame
            st.dataframe(data.head(max_rows), use_container_width=True)
            st.caption(f"Showing first {min(max_rows, len(data))} of {len(data)} rows")
        else:
            st.write(data)


def show_config_validation():
    """Show configuration validation warnings."""
    warnings = Config.validate()
    if warnings:
        with st.sidebar:
            with st.expander("⚠️ Configuration Warnings", expanded=False):
                for warning in warnings:
                    st.warning(warning)
