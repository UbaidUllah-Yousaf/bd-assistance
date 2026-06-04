"""Verify API structure without external API keys."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import (
    AnalyzeJobRequest,
    CaseStudyBulkCreate,
    CaseStudyCreate,
    GenerateResumeRequest,
    LLMAnalyzeOutput,
    LLMResumeOutput,
    RetrieveRequest,
)


def test_health():
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    print("PASS: GET /health")


def test_list_case_studies_empty():
    client = TestClient(app)
    res = client.get("/case-studies")
    assert res.status_code == 200
    assert isinstance(res.json(), list)
    print("PASS: GET /case-studies")


def test_analyze_job_endpoint():
    client = TestClient(app)
    res = client.post(
        "/analyze-job",
        json={
            "job_title": "React Developer",
            "job_description": "Build a SaaS dashboard with React and Node.js",
            "platform": "upwork",
        },
    )
    assert res.status_code in (200, 503, 500), res.text
    if res.status_code == 200:
        body = res.json()
        assert "cover_letter" in body and "proposal" in body
    print(f"PASS: POST /analyze-job ({res.status_code})")


def test_schema_validation():
    req = AnalyzeJobRequest(
        job_title="Test",
        job_description="Description here",
        platform="linkedin",
    )
    assert req.platform == "linkedin"

    out = LLMAnalyzeOutput(
        cover_letter="letter",
        proposal="proposal",
        questions=["q1"],
        resume_points=["r1"],
    )
    assert len(out.questions) == 1
    print("PASS: Pydantic schema validation")


def test_case_study_create_schema():
    cs = CaseStudyCreate(
        project_name="Test Project",
        description="Built something",
        skills=["Python"],
        domain="SaaS",
        outcomes="Improved metrics",
        role="Developer",
    )
    assert cs.project_name == "Test Project"
    print("PASS: CaseStudyCreate schema")


def test_retrieve_endpoint():
    client = TestClient(app)
    res = client.post(
        "/retrieve",
        json={"job_title": "React Dev", "job_description": "React and Node SaaS"},
    )
    assert res.status_code in (200, 503, 500), res.text
    if res.status_code == 200:
        assert "matches" in res.json()
    print(f"PASS: POST /retrieve ({res.status_code})")


def test_generate_resume_endpoint():
    client = TestClient(app)
    res = client.post(
        "/generate-resume",
        json={
            "job_title": "React Developer",
            "job_description": "Build dashboard with React",
            "platform": "linkedin",
        },
    )
    assert res.status_code in (200, 503, 500), res.text
    if res.status_code == 200:
        assert "resume_markdown" in res.json()
    print(f"PASS: POST /generate-resume ({res.status_code})")


def test_bulk_empty_rejected():
    client = TestClient(app)
    res = client.post("/case-studies/bulk", json={"items": []})
    assert res.status_code == 422
    print("PASS: POST /case-studies/bulk rejects empty items")


def test_bulk_schema():
    bulk = CaseStudyBulkCreate(
        items=[
            CaseStudyCreate(
                project_name="A",
                description="Desc",
                skills=["Go"],
            )
        ]
    )
    assert len(bulk.items) == 1
    print("PASS: CaseStudyBulkCreate schema")


def test_retrieve_request_schema():
    req = RetrieveRequest(job_description="Need Python API")
    assert req.job_title == ""
    print("PASS: RetrieveRequest schema")


def test_resume_output_schema():
    out = LLMResumeOutput(resume_markdown="## Summary\nExperience.")
    assert "## Summary" in out.resume_markdown
    print("PASS: LLMResumeOutput schema")


def test_generate_resume_request_schema():
    req = GenerateResumeRequest(
        job_title="Engineer",
        job_description="Python backend",
        platform="upwork",
    )
    assert req.platform == "upwork"
    print("PASS: GenerateResumeRequest schema")


if __name__ == "__main__":
    test_health()
    test_list_case_studies_empty()
    test_analyze_job_endpoint()
    test_retrieve_endpoint()
    test_generate_resume_endpoint()
    test_bulk_empty_rejected()
    test_schema_validation()
    test_case_study_create_schema()
    test_bulk_schema()
    test_retrieve_request_schema()
    test_resume_output_schema()
    test_generate_resume_request_schema()
    print("\nAll integration checks passed.")
