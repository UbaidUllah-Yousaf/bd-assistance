from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.db import get_db
from app.models.schemas import GenerateResumeRequest, GenerateResumeResponse
from app.services import candidate_service, llm

router = APIRouter(tags=["resume"])


def _resolve_candidate(payload: GenerateResumeRequest, db: Session) -> GenerateResumeRequest:
    if not payload.candidate_id:
        return payload

    record = candidate_service.get_candidate(db, payload.candidate_id)
    if not record:
        raise HTTPException(status_code=404, detail="Candidate not found")

    updates = {}
    if not (payload.candidate_name or "").strip():
        updates["candidate_name"] = record.full_name
    if not (payload.candidate_headline or "").strip():
        updates["candidate_headline"] = record.headline
    if not payload.candidate_skills:
        updates["candidate_skills"] = record.skills or []
    if not (payload.candidate_summary or "").strip():
        updates["candidate_summary"] = record.summary

    if updates:
        return payload.model_copy(update=updates)
    return payload


@router.post("/generate-resume", response_model=GenerateResumeResponse)
def generate_resume(
    payload: GenerateResumeRequest,
    db: Session = Depends(get_db),
) -> GenerateResumeResponse:
    try:
        resolved = _resolve_candidate(payload, db)
        return llm.generate_resume(resolved)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {exc}") from exc
