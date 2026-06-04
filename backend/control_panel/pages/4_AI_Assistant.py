import streamlit as st

from lib import api_client, auth
from lib.markdown_render import display_markdown

st.set_page_config(page_title="AI Assistant", page_icon="💬", layout="wide")

auth.require_login()
auth.render_logout_sidebar()

PENDING_KEY = "assistant_pending"

st.title("AI Assistant")
st.caption(
    "Chat about opportunities, BD strategy, and messaging. "
    "Enable case-study grounding to cite your knowledge base."
)

if "assistant_messages" not in st.session_state:
    st.session_state.assistant_messages = []

with st.sidebar:
    st.markdown("### Opportunity context (optional)")
    job_title = st.text_input("Job title", key="assistant_job_title")
    platform = st.selectbox(
        "Platform",
        ["", "linkedin", "upwork"],
        format_func=lambda x: "Any" if x == "" else x.capitalize(),
        key="assistant_platform",
    )
    job_description = st.text_area(
        "Job / RFP description",
        height=160,
        key="assistant_job_description",
    )
    use_rag = st.checkbox("Ground in case studies (RAG)", value=True)

for msg in st.session_state.assistant_messages:
    with st.chat_message(msg["role"]):
        display_markdown(msg["content"])
        if msg.get("matched_projects"):
            with st.expander("Matched case studies"):
                for p in msg["matched_projects"]:
                    st.markdown(
                        f"- **{p['project_name']}** "
                        f"({p.get('relevance_score', 0):.2f})"
                    )

pending = st.session_state.pop(PENDING_KEY, None)
if pending:
    with st.chat_message("assistant"):
        with st.status("AI is thinking…", state="running") as status:
            try:
                result = api_client.assistant_chat(
                    pending["messages"],
                    job_title=pending["job_title"],
                    job_description=pending["job_description"],
                    platform=pending["platform"],
                    use_rag=pending["use_rag"],
                )
                reply = result.get("reply", "")
                matched = result.get("matched_projects") or []
                status.update(label="Response ready", state="complete")
            except api_client.APIError as exc:
                reply = f"Error: {exc}"
                matched = []
                status.update(label="Request failed", state="error")

        display_markdown(reply)
        if matched:
            with st.expander("Matched case studies"):
                for p in matched:
                    st.markdown(
                        f"- **{p['project_name']}** "
                        f"({p.get('relevance_score', 0):.2f})"
                    )

    st.session_state.assistant_messages.append(
        {
            "role": "assistant",
            "content": reply,
            "matched_projects": matched,
        }
    )

if prompt := st.chat_input("Ask anything about BD, this job, or your portfolio…"):
    st.session_state.assistant_messages.append({"role": "user", "content": prompt})
    st.session_state[PENDING_KEY] = {
        "messages": [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.assistant_messages
        ],
        "job_title": job_title.strip(),
        "job_description": job_description.strip(),
        "platform": platform,
        "use_rag": use_rag,
    }
    st.rerun()

if st.session_state.assistant_messages:
    if st.button("Clear conversation"):
        st.session_state.assistant_messages = []
        st.session_state.pop(PENDING_KEY, None)
        st.rerun()
