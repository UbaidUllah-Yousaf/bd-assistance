"""Shared environment for the Streamlit control panel (backend/.env + process env)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(BACKEND_ROOT / ".env")

_DEFAULT_API_BASE_URL = "http://localhost:8000"


def api_base_url() -> str:
    raw = (os.getenv("API_BASE_URL") or _DEFAULT_API_BASE_URL).strip()
    return raw.rstrip("/") or _DEFAULT_API_BASE_URL
