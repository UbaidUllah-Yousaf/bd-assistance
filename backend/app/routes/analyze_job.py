from fastapi import APIRouter, HTTPException

from app.models.schemas import AnalyzeJobRequest, AnalyzeJobResponse
from app.services import llm

router = APIRouter(tags=["analyze"])


@router.post("/analyze-job", response_model=AnalyzeJobResponse)
def analyze_job(payload: AnalyzeJobRequest) -> AnalyzeJobResponse:
    try:
        return llm.analyze_job(payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        detail = str(exc)
        status = 503 if "overloaded" in detail.lower() or "unavailable" in detail.lower() else 500
        raise HTTPException(status_code=status, detail=detail) from exc
