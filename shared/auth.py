"""Simple authentication for Streamlit apps."""
import streamlit as st
from typing import Optional, Tuple
from passlib.hash import bcrypt
from datetime import datetime, timedelta
from shared.config import Config


class SimpleAuth:
    """Simple authentication system for Streamlit apps."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password for storing."""
        return bcrypt.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a stored password against one provided by user."""
        return bcrypt.verify(plain_password, hashed_password)

    @staticmethod
    def is_authenticated() -> bool:
        """Check if user is authenticated."""
        if not Config.ENABLE_AUTH:
            return True

        return st.session_state.get('authenticated', False)

    @staticmethod
    def get_current_user() -> Optional[str]:
        """Get the current authenticated user."""
        return st.session_state.get('username')

    @staticmethod
    def login(username: str, password: str) -> bool:
        """
        Authenticate a user.

        Args:
            username: Username
            password: Password

        Returns:
            True if authentication successful, False otherwise
        """
        # Simple authentication - in production, use a proper user database
        if username == Config.DEFAULT_ADMIN_EMAIL and password == Config.DEFAULT_ADMIN_PASSWORD:
            st.session_state['authenticated'] = True
            st.session_state['username'] = username
            st.session_state['login_time'] = datetime.now()
            return True
        return False

    @staticmethod
    def logout():
        """Logout the current user."""
        st.session_state['authenticated'] = False
        st.session_state.pop('username', None)
        st.session_state.pop('login_time', None)

    @staticmethod
    def check_session_timeout() -> bool:
        """Check if the session has timed out."""
        if not Config.ENABLE_AUTH or not st.session_state.get('authenticated'):
            return False

        login_time = st.session_state.get('login_time')
        if not login_time:
            return True

        elapsed = datetime.now() - login_time
        if elapsed > timedelta(seconds=Config.SESSION_TIMEOUT):
            SimpleAuth.logout()
            return True

        return False

    @staticmethod
    def show_login_page() -> bool:
        """
        Display login page and handle authentication.

        Returns:
            True if user is authenticated, False otherwise
        """
        st.markdown("""
            <style>
            .login-container {
                max-width: 400px;
                margin: 100px auto;
                padding: 2rem;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            </style>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.title("🔒 Login")
            st.markdown("---")

            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your email")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit = st.form_submit_button("Login", use_container_width=True)

                if submit:
                    if SimpleAuth.login(username, password):
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Please try again.")

            st.markdown("---")
            st.caption("Contact your administrator if you need access.")

        return False

    @staticmethod
    def require_auth(func):
        """Decorator to require authentication for a function."""
        def wrapper(*args, **kwargs):
            if not Config.ENABLE_AUTH:
                return func(*args, **kwargs)

            if SimpleAuth.check_session_timeout():
                st.warning("⚠️ Your session has expired. Please login again.")
                SimpleAuth.show_login_page()
                return None

            if not SimpleAuth.is_authenticated():
                SimpleAuth.show_login_page()
                return None

            return func(*args, **kwargs)

        return wrapper


def show_user_info():
    """Display user information in sidebar."""
    if Config.ENABLE_AUTH and SimpleAuth.is_authenticated():
        with st.sidebar:
            st.markdown("---")
            user = SimpleAuth.get_current_user()
            st.caption(f"👤 Logged in as: {user}")
            if st.button("Logout", use_container_width=True):
                SimpleAuth.logout()
                st.rerun()
