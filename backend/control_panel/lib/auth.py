"""Streamlit admin authentication (credentials from backend/.env)."""

from __future__ import annotations

import hashlib
import hmac
import os
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

_BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_BACKEND_ROOT / ".env")

ADMIN_USERNAME = os.getenv("STREAMLIT_ADMIN_USERNAME", "admin").strip()
ADMIN_PASSWORD = os.getenv("STREAMLIT_ADMIN_PASSWORD", "")
SESSION_KEY = "admin_authenticated"
COOKIE_NAME = "bd_admin_session"
COOKIE_DAYS = max(1, int(os.getenv("STREAMLIT_AUTH_COOKIE_DAYS", "7")))


def is_authenticated() -> bool:
    return st.session_state.get(SESSION_KEY) is True


def _signing_key() -> bytes:
    secret = os.getenv("STREAMLIT_AUTH_SECRET", ADMIN_PASSWORD).strip()
    return secret.encode("utf-8")


def _make_auth_token() -> str:
    expiry = int(time.time()) + COOKIE_DAYS * 86400
    payload = f"{expiry}:{ADMIN_USERNAME}"
    sig = hmac.new(_signing_key(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{expiry}.{sig}"


def _verify_auth_token(token: str) -> bool:
    if not ADMIN_PASSWORD or not _signing_key():
        return False
    try:
        expiry_str, sig = token.split(".", 1)
        expiry = int(expiry_str)
    except (ValueError, TypeError):
        return False
    if time.time() > expiry:
        return False
    payload = f"{expiry}:{ADMIN_USERNAME}"
    expected = hmac.new(_signing_key(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expected)


def _read_auth_cookie() -> str | None:
    try:
        return st.context.cookies[COOKIE_NAME]
    except KeyError:
        return None


def _restore_auth_from_cookie() -> bool:
    token = _read_auth_cookie()
    if token and _verify_auth_token(token):
        st.session_state[SESSION_KEY] = True
        return True
    return False


def _set_auth_cookie() -> None:
    token = _make_auth_token()
    max_age = COOKIE_DAYS * 86400
    components.html(
        f"""<script>
        document.cookie = "{COOKIE_NAME}={token}; path=/; max-age={max_age}; SameSite=Lax";
        </script>""",
        height=0,
        width=0,
    )


def _clear_auth_cookie() -> None:
    components.html(
        f"""<script>
        document.cookie = "{COOKIE_NAME}=; path=/; max-age=0; SameSite=Lax";
        </script>""",
        height=0,
        width=0,
    )


def _credentials_match(username: str, password: str) -> bool:
    if not ADMIN_PASSWORD:
        return False
    user_ok = hmac.compare_digest(username.strip(), ADMIN_USERNAME)
    pass_ok = hmac.compare_digest(password, ADMIN_PASSWORD)
    return user_ok and pass_ok


def show_login_page() -> None:
    st.title("Admin Login")
    st.caption("Sign in to access the BD Assistant control panel.")

    if not ADMIN_PASSWORD:
        st.error(
            "Admin login is not configured. Set `STREAMLIT_ADMIN_PASSWORD` in "
            "`backend/.env`, then restart Streamlit."
        )
        return

    with st.form("admin_login_form", clear_on_submit=False):
        username = st.text_input("Username", value=ADMIN_USERNAME)
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

    if submitted:
        if _credentials_match(username, password):
            st.session_state[SESSION_KEY] = True
            _set_auth_cookie()
            st.rerun()
        st.error("Invalid username or password.")


def require_login() -> None:
    if is_authenticated():
        return
    if _restore_auth_from_cookie():
        return
    show_login_page()
    st.stop()


def render_logout_sidebar() -> None:
    if not is_authenticated():
        return
    with st.sidebar:
        st.divider()
        st.caption(f"Signed in as **{ADMIN_USERNAME}**")
        if st.button("Sign out", use_container_width=True, key="admin_logout"):
            st.session_state[SESSION_KEY] = False
            _clear_auth_cookie()
            st.rerun()
