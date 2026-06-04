from fastapi import APIRouter, HTTPException

from app.models.schemas import RetrieveRequest, RetrieveResponse
from app.services import rag

router = APIRouter(tags=["retrieve"])


@router.post("/retrieve", response_model=RetrieveResponse)
def retrieve(payload: RetrieveRequest) -> RetrieveResponse:
    try:
        matches = rag.retrieve_matches_detail(
            payload.job_title,
            payload.job_description,
            top_k=payload.top_k,
        )
        return RetrieveResponse(matches=matches)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {exc}") from exc
