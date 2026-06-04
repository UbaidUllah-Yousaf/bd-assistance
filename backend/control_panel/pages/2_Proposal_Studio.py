import streamlit as st

from lib import api_client, auth
from lib.markdown_render import display_markdown

st.set_page_config(page_title="Proposal Studio", page_icon="📋", layout="wide")

auth.require_login()
auth.render_logout_sidebar()

st.title("Proposal Studio")
st.caption(
    "Retrieve grounded case studies from your knowledge base, then generate cover letters, "
    "proposals, questions, and resume highlights."
)

col1, col2 = st.columns(2)
with col1:
    job_title = st.text_input("Job title", value=st.session_state.get("playground_title", ""))
with col2:
    platform = st.selectbox("Platform", ["linkedin", "upwork"], index=0)

job_description = st.text_area(
    "Job description",
    height=220,
    value=st.session_state.get("playground_description", ""),
)

c_retrieve, c_generate = st.columns(2)

with c_retrieve:
    if st.button("Retrieve similar projects", type="primary", use_container_width=True):
        if not job_description.strip():
            st.error("Job description is required.")
        else:
            st.session_state["playground_title"] = job_title
            st.session_state["playground_description"] = job_description
            try:
                with st.spinner("Querying Pinecone…"):
                    result = api_client.retrieve(job_title, job_description)
                st.session_state["retrieve_result"] = result
            except api_client.APIError as exc:
                st.error(str(exc))

with c_generate:
    if st.button("Generate proposal package", use_container_width=True):
        if not job_description.strip():
            st.error("Job description is required.")
        elif not job_title.strip():
            st.error("Job title is required for generation.")
        else:
            st.session_state["playground_title"] = job_title
            st.session_state["playground_description"] = job_description
            try:
                with st.status("AI is generating your proposal package…", state="running") as status:
                    result = api_client.analyze_job(job_title, job_description, platform)
                    status.update(label="Generation complete", state="complete")
                st.session_state["analyze_result"] = result
            except api_client.APIError as exc:
                st.error(str(exc))

if "retrieve_result" in st.session_state:
    matches = st.session_state["retrieve_result"].get("matches", [])
    st.subheader(f"Retrieved projects ({len(matches)})")
    if not matches:
        st.warning("No matches. Add case studies to the knowledge base first.")
    else:
        for m in matches:
            st.markdown(
                f"**{m['project_name']}** — score: `{m['relevance_score']}` | domain: {m.get('domain') or '—'}"
            )
            if m.get("skills"):
                st.caption("Skills: " + ", ".join(m["skills"]))
            if m.get("description_excerpt"):
                st.text(m["description_excerpt"][:400])
            st.divider()

if "analyze_result" in st.session_state:
    data = st.session_state["analyze_result"]
    st.subheader("Generated outputs")

    if data.get("matched_projects"):
        st.markdown("**Grounded in these case studies:**")
        cols = st.columns(min(len(data["matched_projects"]), 4))
        for i, p in enumerate(data["matched_projects"]):
            cols[i % len(cols)].metric(p["project_name"], f"{p['relevance_score']:.2f}")

    tab_cover, tab_proposal, tab_questions, tab_resume = st.tabs(
        ["Cover letter", "Proposal", "Questions", "Resume highlights"]
    )
    with tab_cover:
        display_markdown(data.get("cover_letter", ""))
    with tab_proposal:
        display_markdown(data.get("proposal", ""))
    with tab_questions:
        for q in data.get("questions", []):
            display_markdown(f"- {q}")
    with tab_resume:
        for point in data.get("resume_points", []):
            display_markdown(f"- {point}")

    if st.button("Send job to Resume Builder"):
        st.session_state["resume_title"] = job_title
        st.session_state["resume_description"] = job_description
        st.session_state["resume_platform"] = platform
        st.success("Job saved for Resume Builder — open that page from the sidebar.")
