"""Pure candidate helpers (no Streamlit) for API payloads and parsing."""

from __future__ import annotations


def parse_skills_text(raw: str) -> list[str]:
    if not raw.strip():
        return []
    return [s.strip() for s in raw.replace(";", ",").split(",") if s.strip()]


def build_candidate_payload(
    *,
    full_name: str,
    headline: str,
    email: str,
    phone: str,
    location: str,
    website: str,
    skills: list[str],
    summary: str,
) -> dict:
    return {
        "full_name": full_name.strip(),
        "headline": headline.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "location": location.strip(),
        "website": website.strip(),
        "skills": skills,
        "summary": summary.strip(),
    }
