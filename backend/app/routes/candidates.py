from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.db import get_db
from app.models.schemas import CandidateCreate, CandidateResponse, CandidateUpdate
from app.services import candidate_service

router = APIRouter(prefix="/candidates", tags=["candidates"])


@router.get("", response_model=list[CandidateResponse])
def list_candidates(db: Session = Depends(get_db)) -> list[CandidateResponse]:
    return candidate_service.list_candidates(db)


@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(candidate_id: str, db: Session = Depends(get_db)) -> CandidateResponse:
    record = candidate_service.get_candidate(db, candidate_id)
    if not record:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return record


@router.post("", response_model=CandidateResponse, status_code=201)
def create_candidate(
    payload: CandidateCreate,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    return candidate_service.create_candidate(db, payload)


@router.put("/{candidate_id}", response_model=CandidateResponse)
def update_candidate(
    candidate_id: str,
    payload: CandidateUpdate,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    record = candidate_service.update_candidate(db, candidate_id, payload)
    if not record:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return record


@router.delete("/{candidate_id}", status_code=204)
def delete_candidate(candidate_id: str, db: Session = Depends(get_db)) -> None:
    if not candidate_service.delete_candidate(db, candidate_id):
        raise HTTPException(status_code=404, detail="Candidate not found")
