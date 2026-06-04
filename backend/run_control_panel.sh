#!/usr/bin/env bash
# Run Streamlit control panel (part of backend). Requires API on port 8000.
cd "$(dirname "$0")"
exec streamlit run control_panel/Overview.py --server.port 8501
