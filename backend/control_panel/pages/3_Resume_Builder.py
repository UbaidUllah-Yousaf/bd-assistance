import streamlit as st
import streamlit.components.v1 as components

from lib import api_client, auth
from lib.candidate_helpers import (
    apply_candidate_to_session,
    clear_candidate_session,
    clear_manage_edit_form,
    ensure_candidate_profile_ready,
    get_contact_dict,
    load_candidate_into_manage_form,
    profile_widget_suffix,
    sync_picker_before_widgets,
    sync_resume_profile_from_widgets,
)
from lib.candidate_utils import build_candidate_payload, parse_skills_text
from lib.resume_preview import render_html_preview
from lib.resume_print import render_print_resume
from lib.resume_styles import inject_page_css
from lib.resume_export import markdown_to_ats_plain_text
from lib.resume_templates import (
    COLOR_PRESETS,
    RESUME_TEMPLATES,
    default_template_id,
    get_template,
    resolve_template_id,
)

st.set_page_config(page_title="Resume Builder", page_icon="📄", layout="wide")

auth.require_login()
auth.render_logout_sidebar()

st.markdown(inject_page_css(), unsafe_allow_html=True)

st.title("Resume Builder")
st.caption(
    "ATS-standard templates (single column, standard headings, plain skills). "
    "Generate a tailored resume, then **Print / Save as PDF** or download plain text for job portals."
)

_default_tpl = default_template_id()
if "resume_template_id" not in st.session_state:
    st.session_state["resume_template_id"] = _default_tpl
st.session_state["resume_template_id"] = resolve_template_id(
    st.session_state.get("resume_template_id", _default_tpl)
)
if "resume_template_prev" not in st.session_state:
    st.session_state["resume_template_prev"] = st.session_state["resume_template_id"]
if "resume_primary_color" not in st.session_state:
    st.session_state["resume_primary_color"] = get_template(_default_tpl).default_primary
if "resume_accent_color" not in st.session_state:
    st.session_state["resume_accent_color"] = get_template(_default_tpl).default_accent
if "resume_skills" not in st.session_state:
    st.session_state["resume_skills"] = []
if "resume_selected_candidate_id" not in st.session_state:
    st.session_state["resume_selected_candidate_id"] = ""
if "resume_cand_edit_id" not in st.session_state:
    st.session_state["resume_cand_edit_id"] = None
if "resume_candidate_picker" not in st.session_state:
    st.session_state["resume_candidate_picker"] = (
        st.session_state.get("resume_selected_candidate_id") or ""
    )


@st.cache_data(ttl=30)
def _load_candidates() -> list[dict]:
    return api_client.list_candidates()


def _refresh_candidates() -> list[dict]:
    _load_candidates.clear()
    return _load_candidates()


# ── Candidates ─────────────────────────────────────────────────────────────
st.subheader("Candidate")

try:
    candidates = _load_candidates()
except api_client.APIError as exc:
    st.error(str(exc))
    candidates = []

sync_picker_before_widgets()

col_sel, col_actions = st.columns([2, 1])
with col_sel:
    id_to_candidate = {c["id"]: c for c in candidates}
    options = [""] + list(id_to_candidate.keys())

    def _label(cid: str) -> str:
        if not cid:
            return "— Select a candidate —"
        c = id_to_candidate[cid]
        n_skills = len(c.get("skills") or [])
        return f"{c['full_name']} ({n_skills} skills)"

    picked = st.selectbox(
        "Choose from your team",
        options=options,
        format_func=_label,
        key="resume_candidate_picker",
    )

with col_actions:
    if st.button("Refresh list", use_container_width=True):
        candidates = _refresh_candidates()
        id_to_candidate = {c["id"]: c for c in candidates}
        st.rerun()

if picked != st.session_state.get("resume_selected_candidate_id"):
    if picked:
        apply_candidate_to_session(id_to_candidate[picked])
    else:
        clear_candidate_session()
    st.rerun()

if picked and picked in id_to_candidate:
    c = id_to_candidate[picked]
    st.success(f"Loaded **{c['full_name']}** — profile and skills populated below.")

with st.expander("Add or manage candidates"):
    editing_cand_id = st.session_state.get("resume_cand_edit_id")
    tab_form, tab_list = st.tabs(["Add / edit", "Existing"])

    with tab_form:
        if editing_cand_id:
            st.markdown("**Edit candidate**")
            if st.button("Cancel edit", key="resume_cand_cancel_edit"):
                clear_manage_edit_form()
                st.rerun()
        else:
            st.markdown("**Add candidate**")

        form_key = f"candidate_form_{editing_cand_id or 'new'}"
        with st.form(form_key):
            nc_name = st.text_input(
                "Full name *",
                value=st.session_state.get("resume_cand_form_name", ""),
            )
            nc_headline = st.text_input(
                "Headline",
                value=st.session_state.get("resume_cand_form_headline", ""),
            )
            nc_skills = st.text_input(
                "Skills (comma-separated) *",
                placeholder="Python, React, AWS",
                value=st.session_state.get("resume_cand_form_skills", ""),
            )
            nc_email = st.text_input(
                "Email",
                value=st.session_state.get("resume_cand_form_email", ""),
            )
            nc_phone = st.text_input(
                "Phone",
                value=st.session_state.get("resume_cand_form_phone", ""),
            )
            nc_location = st.text_input(
                "Location",
                value=st.session_state.get("resume_cand_form_location", ""),
            )
            nc_website = st.text_input(
                "Website / LinkedIn",
                value=st.session_state.get("resume_cand_form_website", ""),
            )
            nc_summary = st.text_area(
                "Short summary",
                height=80,
                value=st.session_state.get("resume_cand_form_summary", ""),
            )
            submit_label = "Update candidate" if editing_cand_id else "Save candidate"
            if st.form_submit_button(submit_label, type="primary"):
                if not nc_name.strip() or not nc_skills.strip():
                    st.error("Name and skills are required.")
                else:
                    payload = build_candidate_payload(
                        full_name=nc_name,
                        headline=nc_headline,
                        email=nc_email,
                        phone=nc_phone,
                        location=nc_location,
                        website=nc_website,
                        skills=parse_skills_text(nc_skills),
                        summary=nc_summary,
                    )
                    try:
                        if editing_cand_id:
                            saved = api_client.update_candidate(editing_cand_id, payload)
                            st.success(f"Updated {saved['full_name']}.")
                        else:
                            saved = api_client.create_candidate(payload)
                            st.success(f"Saved {saved['full_name']}.")
                        _load_candidates.clear()
                        clear_manage_edit_form()
                        apply_candidate_to_session(saved, sync_picker=True)
                        st.rerun()
                    except api_client.APIError as exc:
                        st.error(str(exc))

    with tab_list:
        if not candidates:
            st.info("No candidates yet. Run `python -m app.scripts.seed` or add one above.")
        for cand in candidates:
            cc1, cc2, cc3, cc4 = st.columns([3, 1, 1, 1])
            skills_txt = ", ".join(cand.get("skills") or [])
            with cc1:
                st.markdown(f"**{cand['full_name']}** — {skills_txt or 'no skills'}")
            with cc2:
                if st.button("Load", key=f"load_{cand['id']}", use_container_width=True):
                    apply_candidate_to_session(cand, sync_picker=True)
                    st.rerun()
            with cc3:
                if st.button("Edit", key=f"edit_{cand['id']}", use_container_width=True):
                    load_candidate_into_manage_form(cand)
                    st.rerun()
            with cc4:
                if st.button("Delete", key=f"del_{cand['id']}", use_container_width=True):
                    try:
                        api_client.delete_candidate(cand["id"])
                        _load_candidates.clear()
                        if st.session_state.get("resume_cand_edit_id") == cand["id"]:
                            clear_manage_edit_form()
                        if st.session_state.get("resume_selected_candidate_id") == cand["id"]:
                            clear_candidate_session()
                        st.rerun()
                    except api_client.APIError as exc:
                        st.error(str(exc))

st.markdown("---")

# ── Profile (editable after candidate load) ────────────────────────────────
st.subheader("Profile & skills")

if picked and picked in id_to_candidate:
    ensure_candidate_profile_ready(id_to_candidate[picked])

profile_suffix = profile_widget_suffix()
p1, p2 = st.columns(2)
with p1:
    candidate_name = st.text_input(
        "Full name",
        key=f"profile_name_{profile_suffix}",
    )
    headline = st.text_input(
        "Headline",
        key=f"profile_headline_{profile_suffix}",
    )
with p2:
    email = st.text_input("Email", key=f"profile_email_{profile_suffix}")
    phone = st.text_input("Phone", key=f"profile_phone_{profile_suffix}")

p3, p4 = st.columns(2)
with p3:
    location = st.text_input("Location", key=f"profile_location_{profile_suffix}")
with p4:
    website = st.text_input("Website / LinkedIn", key=f"profile_website_{profile_suffix}")

summary = st.text_area(
    "Professional summary",
    height=80,
    key=f"profile_summary_{profile_suffix}",
    help="Used by the AI for the tailored summary section.",
)

sync_resume_profile_from_widgets()

default_skills = list(st.session_state.get("resume_skills", []))
all_skill_options = sorted(
    set(default_skills) | {s for c in candidates for s in (c.get("skills") or [])}
)
if not all_skill_options:
    all_skill_options = ["Python"]
skills_widget_key = f"skills_{st.session_state.get('resume_selected_candidate_id') or 'manual'}"
if skills_widget_key not in st.session_state:
    st.session_state[skills_widget_key] = [
        s for s in default_skills if s in all_skill_options
    ]
selected_skills = st.multiselect(
    "Skills (auto-filled when you select a candidate)",
    options=all_skill_options,
    help="Edit selection before generating; these are sent to the AI and shown on the resume.",
    key=skills_widget_key,
)
st.session_state["resume_skills"] = selected_skills

if selected_skills:
    st.caption(" · ".join(selected_skills))

selected_id = st.session_state.get("resume_selected_candidate_id")
if selected_id:
    save_col, _ = st.columns([1, 3])
    with save_col:
        if st.button("Save profile to candidate", use_container_width=True):
            sync_resume_profile_from_widgets()
            payload = build_candidate_payload(
                full_name=st.session_state.get("resume_candidate_name", ""),
                headline=st.session_state.get("resume_headline", ""),
                email=st.session_state.get("resume_email", ""),
                phone=st.session_state.get("resume_phone", ""),
                location=st.session_state.get("resume_location", ""),
                website=st.session_state.get("resume_website", ""),
                skills=selected_skills,
                summary=st.session_state.get("resume_summary", ""),
            )
            try:
                updated = api_client.update_candidate(selected_id, payload)
                _load_candidates.clear()
                apply_candidate_to_session(updated, sync_widget_keys=False)
                st.success(f"Saved profile for **{updated['full_name']}**.")
                st.rerun()
            except api_client.APIError as exc:
                st.error(str(exc))

# ── Job ────────────────────────────────────────────────────────────────────
st.subheader("Target job")
j1, j2 = st.columns([2, 1])
with j1:
    job_title = st.text_input("Job title *", value=st.session_state.get("resume_title", ""))
with j2:
    platform = st.selectbox(
        "Platform",
        ["linkedin", "upwork"],
        index=0 if st.session_state.get("resume_platform", "linkedin") == "linkedin" else 1,
    )
job_description = st.text_area(
    "Job description *",
    height=160,
    value=st.session_state.get("resume_description", ""),
)

# ── Appearance ─────────────────────────────────────────────────────────────
with st.expander("Template & colors", expanded=False):
    a1, a2 = st.columns(2)
    with a1:
        template_names = {t.id: t.name for t in RESUME_TEMPLATES}
        selected_template_id = st.selectbox(
            "Template",
            options=[t.id for t in RESUME_TEMPLATES],
            format_func=lambda tid: template_names[tid],
            index=[t.id for t in RESUME_TEMPLATES].index(st.session_state["resume_template_id"])
            if st.session_state["resume_template_id"] in template_names
            else 0,
        )
        if selected_template_id != st.session_state.get("resume_template_prev"):
            tpl = get_template(selected_template_id)
            st.session_state["resume_primary_color"] = tpl.default_primary
            st.session_state["resume_accent_color"] = tpl.default_accent
            st.session_state["resume_template_prev"] = selected_template_id
        st.session_state["resume_template_id"] = selected_template_id
        template = get_template(selected_template_id)
        st.caption(template.description)

        preset_labels = [p[0] for p in COLOR_PRESETS]
        preset_choice = st.selectbox("Color preset", ["Custom"] + preset_labels)
        if preset_choice != "Custom":
            preset = next(p for p in COLOR_PRESETS if p[0] == preset_choice)
            st.session_state["resume_primary_color"] = preset[1]
            st.session_state["resume_accent_color"] = preset[2]

    with a2:
        st.caption(
            "All templates use ATS-safe single-column layout and comma-separated skills. "
            "Colors are cosmetic only."
        )
        primary_color = st.color_picker("Primary", st.session_state["resume_primary_color"])
        accent_color = st.color_picker("Accent", st.session_state["resume_accent_color"])
        st.session_state["resume_primary_color"] = primary_color
        st.session_state["resume_accent_color"] = accent_color

    _sample_md = """## Professional Summary
Senior engineer with cloud delivery experience.

## Work Experience
### Sample Project | Tech Lead
- Delivered APIs on time
- Improved reliability per documented outcomes

## Technical Skills
Python, FastAPI, AWS"""
    _sample_html = render_html_preview(
        _sample_md,
        template,
        st.session_state["resume_primary_color"],
        st.session_state["resume_accent_color"],
        "Alex Morgan",
        "Senior Software Engineer",
        {"email": "alex@example.com", "phone": "(555) 010-0200", "location": "Remote"},
    )
    st.markdown("**Template style preview**")
    components.html(_sample_html, height=300, scrolling=True)

template = get_template(st.session_state["resume_template_id"])
contact = get_contact_dict()
skills_list = st.session_state.get("resume_skills", [])

generate = st.button("Generate tailored resume", type="primary", use_container_width=True)

def _current_markdown() -> str:
    if "resume_result" in st.session_state:
        return st.session_state["resume_result"].get("resume_markdown", "")
    summary = st.session_state.get("resume_summary", "").strip()
    skills = st.session_state.get("resume_skills", [])
    summary_body = (
        summary
        if summary
        else "_Add a professional summary in Profile & skills, then generate._"
    )
    if skills:
        skills_body = "\n".join(f"- {s}" for s in skills)
    else:
        skills_body = "- Select a candidate or choose skills above"
    return f"""## Professional Summary
{summary_body}

## Work Experience
_Matched case studies appear here after you click **Generate tailored resume**._

## Technical Skills
{skills_body}
"""


def _build_preview_html(md: str) -> str:
    return render_html_preview(
        md,
        template,
        st.session_state["resume_primary_color"],
        st.session_state["resume_accent_color"],
        candidate_name or "Your Name",
        headline or "Target Role",
        contact,
        skills=skills_list,
    )


preview_md = _current_markdown()
preview_html = _build_preview_html(preview_md)
print_title = candidate_name or job_title or "Resume"

st.subheader("Preview & export")
export_col, _ = st.columns([1, 3])
with export_col:
    plain_text = markdown_to_ats_plain_text(
        preview_md,
        candidate_name=candidate_name or "",
        headline=headline or "",
        contact=contact,
    )
    st.download_button(
        "Download ATS plain text (.txt)",
        data=plain_text,
        file_name=f"{(candidate_name or 'resume').replace(' ', '_')}_ats.txt",
        mime="text/plain",
        use_container_width=True,
        help="Paste into Workday, Greenhouse, or other ATS text fields.",
    )
st.caption(
    "Print → Save as PDF for uploads. Use plain text when the application has a paste-only resume box."
)
render_print_resume(preview_html, print_title, height=820 if "resume_result" in st.session_state else 640)

if generate:
    sync_resume_profile_from_widgets()
    skills_for_api = list(st.session_state.get("resume_skills", []))
    if not job_title.strip() or not job_description.strip():
        st.error("Job title and description are required.")
    elif not candidate_name.strip():
        st.error("Select a candidate or enter a full name.")
    else:
        try:
            with st.spinner("Retrieving projects and generating resume…"):
                result = api_client.generate_resume(
                    job_title,
                    job_description,
                    platform,
                    candidate_id=st.session_state.get("resume_selected_candidate_id") or None,
                    candidate_name=st.session_state.get("resume_candidate_name", ""),
                    candidate_headline=st.session_state.get("resume_headline", ""),
                    candidate_skills=skills_for_api,
                    candidate_summary=st.session_state.get("resume_summary", ""),
                )
            st.session_state["resume_result"] = result
            st.session_state["resume_title"] = job_title
            st.session_state["resume_description"] = job_description
            st.session_state["resume_platform"] = platform
            st.rerun()
        except api_client.APIError as exc:
            st.error(str(exc))

if "resume_result" in st.session_state:
    data = st.session_state["resume_result"]
    md = data.get("resume_markdown", "")

    if data.get("matched_projects"):
        with st.expander("Matched case studies (RAG)"):
            for p in data["matched_projects"]:
                st.caption(f"{p['project_name']} — {p['relevance_score']}")

    with st.expander("Edit raw markdown"):
        st.markdown(md)
