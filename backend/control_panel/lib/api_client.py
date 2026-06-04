import re
from typing import Any

import requests

from lib.settings import api_base_url

API_BASE_URL = api_base_url()
TIMEOUT = 120


class APIError(Exception):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _request(method: str, path: str, **kwargs: Any) -> Any:
    url = f"{API_BASE_URL}{path}"
    try:
        res = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        raise APIError(f"Cannot reach API at {API_BASE_URL}: {exc}") from exc

    if res.status_code >= 400:
        detail = res.text
        try:
            body = res.json()
            detail = body.get("detail", detail)
        except Exception:
            pass
        raise APIError(str(detail), status_code=res.status_code)

    if res.status_code == 204:
        return None
    return res.json()


def health() -> dict:
    return _request("GET", "/health")


def extension_info() -> dict:
    return _request("GET", "/extension/info")


def download_extension_zip() -> tuple[bytes, str]:
    url = f"{API_BASE_URL}/extension/download"
    try:
        res = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise APIError(f"Cannot reach API at {API_BASE_URL}: {exc}") from exc

    if res.status_code >= 400:
        detail = res.text
        try:
            body = res.json()
            detail = body.get("detail", detail)
        except Exception:
            pass
        raise APIError(str(detail), status_code=res.status_code)

    filename = "cf-bd-assistant-extension.zip"
    disposition = res.headers.get("Content-Disposition", "")
    match = re.search(r'filename="?([^";\n]+)"?', disposition)
    if match:
        filename = match.group(1).strip()
    return res.content, filename


def list_case_studies() -> list:
    return _request("GET", "/case-studies")


def create_case_study(payload: dict) -> dict:
    return _request("POST", "/case-studies", json=payload)


def update_case_study(case_study_id: str, payload: dict) -> dict:
    return _request("PUT", f"/case-studies/{case_study_id}", json=payload)


def delete_case_study(case_study_id: str) -> None:
    _request("DELETE", f"/case-studies/{case_study_id}")


def bulk_create_case_studies(items: list[dict]) -> dict:
    return _request("POST", "/case-studies/bulk", json={"items": items})


def retrieve(job_title: str, job_description: str, top_k: int | None = None) -> dict:
    payload: dict = {"job_title": job_title, "job_description": job_description}
    if top_k is not None:
        payload["top_k"] = top_k
    return _request("POST", "/retrieve", json=payload)


def analyze_job(
    job_title: str,
    job_description: str,
    platform: str = "linkedin",
    artifacts: list[str] | None = None,
) -> dict:
    payload: dict = {
        "job_title": job_title,
        "job_description": job_description,
        "platform": platform,
    }
    if artifacts:
        payload["artifacts"] = artifacts
    return _request("POST", "/analyze-job", json=payload)


def list_candidates() -> list:
    return _request("GET", "/candidates")


def get_candidate(candidate_id: str) -> dict:
    return _request("GET", f"/candidates/{candidate_id}")


def create_candidate(payload: dict) -> dict:
    return _request("POST", "/candidates", json=payload)


def update_candidate(candidate_id: str, payload: dict) -> dict:
    return _request("PUT", f"/candidates/{candidate_id}", json=payload)


def delete_candidate(candidate_id: str) -> None:
    _request("DELETE", f"/candidates/{candidate_id}")


def assistant_chat(
    messages: list[dict],
    *,
    job_title: str = "",
    job_description: str = "",
    platform: str = "",
    use_rag: bool = True,
) -> dict:
    return _request(
        "POST",
        "/assistant/chat",
        json={
            "messages": messages,
            "job_title": job_title,
            "job_description": job_description,
            "platform": platform,
            "use_rag": use_rag,
        },
    )


def generate_resume(
    job_title: str,
    job_description: str,
    platform: str = "linkedin",
    *,
    candidate_id: str | None = None,
    candidate_name: str = "",
    candidate_headline: str = "",
    candidate_skills: list[str] | None = None,
    candidate_summary: str = "",
) -> dict:
    payload: dict = {
        "job_title": job_title,
        "job_description": job_description,
        "platform": platform,
        "candidate_name": candidate_name,
        "candidate_headline": candidate_headline,
        "candidate_skills": candidate_skills or [],
        "candidate_summary": candidate_summary,
    }
    if candidate_id:
        payload["candidate_id"] = candidate_id
    return _request("POST", "/generate-resume", json=payload)
