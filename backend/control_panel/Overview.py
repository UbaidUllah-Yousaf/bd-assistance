import streamlit as st

from lib import api_client, auth

st.set_page_config(
    page_title="BD Assistant Control Panel",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

auth.require_login()

st.title("BD Assistant Control Panel")
st.caption(
    "Manage case studies, run grounded retrieval, and generate proposals — "
    "all intelligence runs on the FastAPI backend."
)

try:
    health = api_client.health()
    if health.get("status") == "ok":
        st.success(f"Backend connected ({api_client.API_BASE_URL})")
        if not health.get("gemini_configured"):
            st.warning("GEMINI_API_KEY is not configured on the API. Add it to `backend/.env` and restart uvicorn.")
        if not health.get("pinecone_configured"):
            st.warning("PINECONE_API_KEY is not configured on the API. Add it to `backend/.env` and restart uvicorn.")
    else:
        st.warning(f"Backend responded: {health}")
except api_client.APIError as exc:
    st.error(f"Backend unavailable: {exc}")
    st.info(
        "Start the API from `backend/`: `uvicorn app.main:app --reload --port 8000`, "
        "or set `API_BASE_URL` in `backend/.env` to your deployed API."
    )

st.markdown("---")
st.markdown(
    """
Use the sidebar to navigate:

- **Chrome Extension** — download zip or load unpacked into Chrome/Edge
- **Knowledge Base** — case studies, candidates, bulk import, API status
- **Proposal Studio** — retrieve similar projects and generate cover letters, proposals, and questions
- **Resume Builder** — tailored resume + browser Print / Save as PDF
- **AI Assistant** — general chat grounded in your case studies when RAG is enabled
"""
)

with st.sidebar:
    st.markdown("### Configuration")
    st.code(f"API_BASE_URL={api_client.API_BASE_URL}", language="text")
    st.page_link("pages/0_Chrome_Extension.py", label="Install Chrome Extension", icon="🧩")
    st.page_link("pages/1_Knowledge_Base.py", label="Open Knowledge Base", icon="⚙️")
    st.markdown(f"[API Docs ↗]({api_client.API_BASE_URL}/docs)")
    auth.render_logout_sidebar()
