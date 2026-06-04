"""Helpers for candidate selection in Resume Builder."""

from __future__ import annotations

import streamlit as st

from lib.candidate_utils import build_candidate_payload, parse_skills_text

_PICKER_SYNC_KEY = "_resume_picker_sync"

__all__ = [
    "apply_candidate_to_session",
    "build_candidate_payload",
    "clear_candidate_session",
    "clear_manage_edit_form",
    "ensure_candidate_profile_ready",
    "get_contact_dict",
    "load_candidate_into_manage_form",
    "parse_skills_text",
    "profile_widget_suffix",
    "sync_picker_before_widgets",
    "sync_resume_profile_from_widgets",
]


def sync_picker_before_widgets() -> None:
    """Apply deferred selectbox value before resume_candidate_picker widget renders."""
    if _PICKER_SYNC_KEY in st.session_state:
        st.session_state["resume_candidate_picker"] = st.session_state.pop(_PICKER_SYNC_KEY)


def _queue_picker_sync(candidate_id: str) -> None:
    st.session_state[_PICKER_SYNC_KEY] = candidate_id


def profile_widget_suffix() -> str:
    return st.session_state.get("resume_selected_candidate_id") or "manual"


def _sync_profile_widget_keys(candidate: dict) -> None:
    """Bind Streamlit profile widgets to this candidate (avoids stale values on switch)."""
    cid = candidate.get("id") or "manual"
    st.session_state[f"profile_name_{cid}"] = candidate.get("full_name", "")
    st.session_state[f"profile_headline_{cid}"] = candidate.get("headline", "")
    st.session_state[f"profile_email_{cid}"] = candidate.get("email", "")
    st.session_state[f"profile_phone_{cid}"] = candidate.get("phone", "")
    st.session_state[f"profile_location_{cid}"] = candidate.get("location", "")
    st.session_state[f"profile_website_{cid}"] = candidate.get("website", "")
    st.session_state[f"profile_summary_{cid}"] = candidate.get("summary", "")


def _sync_skills_widget_key(candidate: dict) -> None:
    cid = candidate.get("id")
    if not cid:
        return
    st.session_state[f"skills_{cid}"] = list(candidate.get("skills") or [])


def ensure_candidate_profile_ready(candidate: dict) -> None:
    """Prime profile/skills widget keys before widgets render (same run as selection)."""
    cid = candidate.get("id")
    if not cid:
        return
    if f"profile_name_{cid}" not in st.session_state:
        _sync_profile_widget_keys(candidate)
    if f"skills_{cid}" not in st.session_state:
        _sync_skills_widget_key(candidate)


def load_candidate_into_manage_form(candidate: dict) -> None:
    st.session_state["resume_cand_edit_id"] = candidate["id"]
    st.session_state["resume_cand_form_name"] = candidate.get("full_name", "")
    st.session_state["resume_cand_form_headline"] = candidate.get("headline", "")
    st.session_state["resume_cand_form_skills"] = ", ".join(candidate.get("skills") or [])
    st.session_state["resume_cand_form_email"] = candidate.get("email", "")
    st.session_state["resume_cand_form_phone"] = candidate.get("phone", "")
    st.session_state["resume_cand_form_location"] = candidate.get("location", "")
    st.session_state["resume_cand_form_website"] = candidate.get("website", "")
    st.session_state["resume_cand_form_summary"] = candidate.get("summary", "")


def clear_manage_edit_form() -> None:
    st.session_state["resume_cand_edit_id"] = None
    for key in (
        "resume_cand_form_name",
        "resume_cand_form_headline",
        "resume_cand_form_skills",
        "resume_cand_form_email",
        "resume_cand_form_phone",
        "resume_cand_form_location",
        "resume_cand_form_website",
        "resume_cand_form_summary",
    ):
        st.session_state.pop(key, None)


def sync_resume_profile_from_widgets() -> None:
    """Copy profile widget values into resume_* session keys used by generate."""
    suffix = profile_widget_suffix()
    st.session_state["resume_candidate_name"] = st.session_state.get(f"profile_name_{suffix}", "")
    st.session_state["resume_headline"] = st.session_state.get(f"profile_headline_{suffix}", "")
    st.session_state["resume_email"] = st.session_state.get(f"profile_email_{suffix}", "")
    st.session_state["resume_phone"] = st.session_state.get(f"profile_phone_{suffix}", "")
    st.session_state["resume_location"] = st.session_state.get(f"profile_location_{suffix}", "")
    st.session_state["resume_website"] = st.session_state.get(f"profile_website_{suffix}", "")
    st.session_state["resume_summary"] = st.session_state.get(f"profile_summary_{suffix}", "")


def apply_candidate_to_session(
    candidate: dict,
    *,
    sync_widget_keys: bool = True,
    sync_picker: bool = False,
) -> None:
    """Load candidate data into session.

    Set sync_widget_keys=False when profile widgets are already on screen
    (Streamlit forbids mutating widget-bound keys after instantiation).
    Set sync_picker=True when loading via Load/save (picker widget not yet updated).
    """
    st.session_state["resume_selected_candidate_id"] = candidate["id"]
    st.session_state["resume_candidate_name"] = candidate.get("full_name", "")
    st.session_state["resume_headline"] = candidate.get("headline", "")
    st.session_state["resume_email"] = candidate.get("email", "")
    st.session_state["resume_phone"] = candidate.get("phone", "")
    st.session_state["resume_location"] = candidate.get("location", "")
    st.session_state["resume_website"] = candidate.get("website", "")
    st.session_state["resume_summary"] = candidate.get("summary", "")
    st.session_state["resume_skills"] = list(candidate.get("skills") or [])
    if sync_picker:
        _queue_picker_sync(candidate["id"])
    if sync_widget_keys:
        _sync_profile_widget_keys(candidate)
        _sync_skills_widget_key(candidate)


def clear_candidate_session(*, sync_picker: bool = True) -> None:
    st.session_state["resume_selected_candidate_id"] = ""
    if sync_picker:
        _queue_picker_sync("")
    for key in (
        "resume_candidate_name",
        "resume_headline",
        "resume_email",
        "resume_phone",
        "resume_location",
        "resume_website",
        "resume_summary",
        "resume_skills",
    ):
        st.session_state[key] = "" if key != "resume_skills" else []
    _sync_profile_widget_keys(
        {
            "id": "manual",
            "full_name": "",
            "headline": "",
            "email": "",
            "phone": "",
            "location": "",
            "website": "",
            "summary": "",
        }
    )


def get_contact_dict() -> dict:
    return {
        "email": st.session_state.get("resume_email", ""),
        "phone": st.session_state.get("resume_phone", ""),
        "location": st.session_state.get("resume_location", ""),
        "website": st.session_state.get("resume_website", ""),
    }
