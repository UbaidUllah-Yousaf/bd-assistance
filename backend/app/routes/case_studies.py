from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.db import get_db
from app.models.schemas import (
    CaseStudyBulkCreate,
    CaseStudyBulkResult,
    CaseStudyCreate,
    CaseStudyResponse,
    CaseStudyUpdate,
)
from app.services import case_study_service

router = APIRouter(prefix="/case-studies", tags=["case-studies"])


@router.get("", response_model=list[CaseStudyResponse])
def list_case_studies(db: Session = Depends(get_db)) -> list[CaseStudyResponse]:
    return case_study_service.list_case_studies(db)


@router.post("/bulk", response_model=CaseStudyBulkResult, status_code=201)
def bulk_create_case_studies(
    payload: CaseStudyBulkCreate,
    db: Session = Depends(get_db),
) -> CaseStudyBulkResult:
    try:
        created, errors = case_study_service.bulk_create_case_studies(db, payload.items)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return CaseStudyBulkResult(created=created, errors=errors)


@router.get("/{case_study_id}", response_model=CaseStudyResponse)
def get_case_study(case_study_id: str, db: Session = Depends(get_db)) -> CaseStudyResponse:
    record = case_study_service.get_case_study(db, case_study_id)
    if not record:
        raise HTTPException(status_code=404, detail="Case study not found")
    return record


@router.post("", response_model=CaseStudyResponse, status_code=201)
def create_case_study(payload: CaseStudyCreate, db: Session = Depends(get_db)) -> CaseStudyResponse:
    try:
        return case_study_service.create_case_study(db, payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.put("/{case_study_id}", response_model=CaseStudyResponse)
def update_case_study(
    case_study_id: str,
    payload: CaseStudyUpdate,
    db: Session = Depends(get_db),
) -> CaseStudyResponse:
    try:
        record = case_study_service.update_case_study(db, case_study_id, payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if not record:
        raise HTTPException(status_code=404, detail="Case study not found")
    return record


@router.delete("/{case_study_id}", status_code=204)
def delete_case_study(case_study_id: str, db: Session = Depends(get_db)) -> None:
    deleted = case_study_service.delete_case_study(db, case_study_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Case study not found")
