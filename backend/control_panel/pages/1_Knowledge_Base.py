"""Knowledge base — case studies, candidates, and system status (replaces /admin HTML)."""

import csv
import io
import json

import streamlit as st

from lib import api_client, auth

st.set_page_config(page_title="Knowledge Base", page_icon="⚙️", layout="wide")

auth.require_login()
auth.render_logout_sidebar()

st.title("Knowledge Base")
st.caption("Manage the knowledge base and team candidates. All changes sync through the FastAPI backend (including Pinecone embeddings).")


def _parse_skills(raw: str) -> list[str]:
    if not raw.strip():
        return []
    return [s.strip() for s in raw.replace(";", ",").split(",") if s.strip()]


def _clear_case_study_edit() -> None:
    st.session_state["admin_cs_edit_id"] = None


def _load_case_study_into_form(study: dict) -> None:
    st.session_state["admin_cs_edit_id"] = study["id"]
    st.session_state["admin_cs_name"] = study["project_name"]
    st.session_state["admin_cs_desc"] = study["description"]
    st.session_state["admin_cs_skills"] = ", ".join(study.get("skills") or [])
    st.session_state["admin_cs_domain"] = study.get("domain", "")
    st.session_state["admin_cs_outcomes"] = study.get("outcomes", "")
    st.session_state["admin_cs_role"] = study.get("role", "")


if "admin_cs_edit_id" not in st.session_state:
    _clear_case_study_edit()

tab_cases, tab_candidates, tab_import, tab_system = st.tabs(
    ["Case studies", "Candidates", "Bulk import", "System"]
)

# ── Case studies (replaces legacy /admin HTML) ─────────────────────────────
with tab_cases:
    editing_id = st.session_state.get("admin_cs_edit_id")
    st.subheader("Edit case study" if editing_id else "Add case study")

    with st.form("case_study_form", clear_on_submit=not editing_id):
        project_name = st.text_input(
            "Project name *",
            value=st.session_state.get("admin_cs_name", ""),
        )
        c1, c2 = st.columns(2)
        with c1:
            domain = st.text_input("Domain", value=st.session_state.get("admin_cs_domain", ""))
            role = st.text_input("Role", value=st.session_state.get("admin_cs_role", ""))
        with c2:
            skills_raw = st.text_input(
                "Skills (comma-separated)",
                value=st.session_state.get("admin_cs_skills", ""),
            )
        description = st.text_area(
            "Description *",
            height=120,
            value=st.session_state.get("admin_cs_desc", ""),
        )
        outcomes = st.text_area(
            "Outcomes",
            height=80,
            value=st.session_state.get("admin_cs_outcomes", ""),
        )

        btn_col1, btn_col2, _ = st.columns([1, 1, 2])
        with btn_col1:
            submitted = st.form_submit_button(
                "Update case study" if editing_id else "Save case study",
                type="primary",
                use_container_width=True,
            )
        with btn_col2:
            cancelled = st.form_submit_button("Cancel edit", use_container_width=True) if editing_id else False

        if cancelled:
            _clear_case_study_edit()
            st.rerun()

        if submitted:
            if not project_name.strip() or not description.strip():
                st.error("Project name and description are required.")
            else:
                payload = {
                    "project_name": project_name.strip(),
                    "description": description.strip(),
                    "skills": _parse_skills(skills_raw),
                    "domain": domain.strip(),
                    "outcomes": outcomes.strip(),
                    "role": role.strip(),
                }
                try:
                    if editing_id:
                        api_client.update_case_study(editing_id, payload)
                        st.success("Case study updated and re-synced to Pinecone.")
                    else:
                        api_client.create_case_study(payload)
                        st.success("Case study created and synced to Pinecone.")
                    _clear_case_study_edit()
                    st.rerun()
                except api_client.APIError as exc:
                    st.error(str(exc))

    st.markdown("---")
    st.subheader("Existing case studies")

    try:
        studies = api_client.list_case_studies()
    except api_client.APIError as exc:
        st.error(str(exc))
        studies = []

    if not studies:
        st.info("No case studies yet. Add one above, use **Bulk import**, or run `python -m app.scripts.seed`.")
    else:
        for study in studies:
            cols = st.columns([4, 1, 1])
            with cols[0]:
                st.markdown(f"**{study['project_name']}**")
                meta = f"{study.get('domain') or '—'} · {study.get('role') or '—'}"
                st.caption(meta)
                if study.get("skills"):
                    st.markdown(" ".join(f"`{s}`" for s in study["skills"]))
                st.markdown(study.get("description", "")[:300] + ("…" if len(study.get("description", "")) > 300 else ""))
            with cols[1]:
                if st.button("Edit", key=f"cs_edit_{study['id']}", use_container_width=True):
                    _load_case_study_into_form(study)
                    st.rerun()
            with cols[2]:
                if st.button("Delete", key=f"cs_del_{study['id']}", use_container_width=True):
                    try:
                        api_client.delete_case_study(study["id"])
                        if st.session_state.get("admin_cs_edit_id") == study["id"]:
                            _clear_case_study_edit()
                        st.rerun()
                    except api_client.APIError as exc:
                        st.error(str(exc))
            st.divider()

# ── Candidates ───────────────────────────────────────────────────────────────
with tab_candidates:
    st.subheader("Team candidates")
    st.caption("Used in Resume Builder to auto-fill profile and skills.")

    if "admin_cand_edit_id" not in st.session_state:
        st.session_state["admin_cand_edit_id"] = None

    editing_cand = st.session_state.get("admin_cand_edit_id")

    with st.form("candidate_form"):
        st.markdown("**Edit candidate**" if editing_cand else "**Add candidate**")
        full_name = st.text_input("Full name *", value=st.session_state.get("admin_cand_name", ""))
        headline = st.text_input("Headline", value=st.session_state.get("admin_cand_headline", ""))
        skills_raw = st.text_input(
            "Skills (comma-separated) *",
            value=st.session_state.get("admin_cand_skills", ""),
        )
        c1, c2 = st.columns(2)
        with c1:
            email = st.text_input("Email", value=st.session_state.get("admin_cand_email", ""))
            phone = st.text_input("Phone", value=st.session_state.get("admin_cand_phone", ""))
        with c2:
            location = st.text_input("Location", value=st.session_state.get("admin_cand_location", ""))
            website = st.text_input("Website", value=st.session_state.get("admin_cand_website", ""))
        summary = st.text_area("Summary", value=st.session_state.get("admin_cand_summary", ""), height=80)

        if st.form_submit_button("Save candidate", type="primary"):
            if not full_name.strip() or not skills_raw.strip():
                st.error("Full name and skills are required.")
            else:
                payload = {
                    "full_name": full_name.strip(),
                    "headline": headline.strip(),
                    "email": email.strip(),
                    "phone": phone.strip(),
                    "location": location.strip(),
                    "website": website.strip(),
                    "skills": _parse_skills(skills_raw),
                    "summary": summary.strip(),
                }
                try:
                    if editing_cand:
                        api_client.update_candidate(editing_cand, payload)
                        st.success("Candidate updated.")
                    else:
                        api_client.create_candidate(payload)
                        st.success("Candidate created.")
                    st.session_state["admin_cand_edit_id"] = None
                    st.rerun()
                except api_client.APIError as exc:
                    st.error(str(exc))

    try:
        candidates = api_client.list_candidates()
    except api_client.APIError as exc:
        st.error(str(exc))
        candidates = []

    if not candidates:
        st.info("No candidates yet. Run `python -m app.scripts.seed` or add one above.")
    else:
        for cand in candidates:
            cc1, cc2, cc3 = st.columns([4, 1, 1])
            with cc1:
                st.markdown(f"**{cand['full_name']}** — {cand.get('headline') or '—'}")
                st.caption(", ".join(cand.get("skills") or []) or "no skills")
            with cc2:
                if st.button("Edit", key=f"cand_edit_{cand['id']}", use_container_width=True):
                    st.session_state["admin_cand_edit_id"] = cand["id"]
                    st.session_state["admin_cand_name"] = cand["full_name"]
                    st.session_state["admin_cand_headline"] = cand.get("headline", "")
                    st.session_state["admin_cand_skills"] = ", ".join(cand.get("skills") or [])
                    st.session_state["admin_cand_email"] = cand.get("email", "")
                    st.session_state["admin_cand_phone"] = cand.get("phone", "")
                    st.session_state["admin_cand_location"] = cand.get("location", "")
                    st.session_state["admin_cand_website"] = cand.get("website", "")
                    st.session_state["admin_cand_summary"] = cand.get("summary", "")
                    st.rerun()
            with cc3:
                if st.button("Delete", key=f"cand_del_{cand['id']}", use_container_width=True):
                    try:
                        api_client.delete_candidate(cand["id"])
                        st.rerun()
                    except api_client.APIError as exc:
                        st.error(str(exc))
            st.divider()

# ── Bulk import ────────────────────────────────────────────────────────────
with tab_import:
    st.subheader("Import case studies")
    st.markdown(
        "Upload **JSON** (array) or **CSV** with: `project_name`, `description`, `skills`, `domain`, `outcomes`, `role`."
    )
    uploaded = st.file_uploader("Choose file", type=["json", "csv"])
    if uploaded:
        items: list[dict] = []
        try:
            if uploaded.name.endswith(".json"):
                data = json.load(uploaded)
                if not isinstance(data, list):
                    st.error("JSON must be an array.")
                else:
                    items = data
            else:
                reader = csv.DictReader(io.StringIO(uploaded.read().decode("utf-8")))
                for row in reader:
                    skills = row.get("skills", "")
                    items.append(
                        {
                            "project_name": row.get("project_name", "").strip(),
                            "description": row.get("description", "").strip(),
                            "skills": _parse_skills(skills) if isinstance(skills, str) else skills,
                            "domain": row.get("domain", "").strip(),
                            "outcomes": row.get("outcomes", "").strip(),
                            "role": row.get("role", "").strip(),
                        }
                    )
        except Exception as exc:
            st.error(f"Parse error: {exc}")

        if items:
            st.write(f"**{len(items)}** rows ready (max 50 per import).")
            if st.button("Import", type="primary"):
                try:
                    result = api_client.bulk_create_case_studies(items[:50])
                    st.success(f"Created {len(result.get('created', []))} case studies.")
                    for err in result.get("errors", []):
                        st.warning(err)
                    st.rerun()
                except api_client.APIError as exc:
                    st.error(str(exc))

# ── System ─────────────────────────────────────────────────────────────────
with tab_system:
    st.subheader("API status")
    try:
        health = api_client.health()
        st.json(health)
        if health.get("gemini_configured"):
            st.success("Gemini API key configured")
        else:
            st.warning("Set GEMINI_API_KEY in backend/.env")
        if health.get("pinecone_configured"):
            st.success("Pinecone API key configured")
        else:
            st.warning("Set PINECONE_API_KEY in backend/.env")
    except api_client.APIError as exc:
        st.error(str(exc))

    st.subheader("Configuration")
    st.code(f"API_BASE_URL={api_client.API_BASE_URL}", language="text")
    st.markdown(f"[API documentation ↗]({api_client.API_BASE_URL}/docs)")

    st.subheader("Seed sample data")
    st.code("cd backend && python -m app.scripts.seed", language="bash")
