#!/usr/bin/env bash
# Run Streamlit control panel (part of backend). Set API_BASE_URL in backend/.env.
cd "$(dirname "$0")"
if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi
exec streamlit run control_panel/Overview.py --server.port 8501
