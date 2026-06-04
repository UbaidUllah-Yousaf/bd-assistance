from sqlalchemy.orm import Session

from app.models.db import CandidateModel
from app.models.schemas import CandidateCreate, CandidateUpdate


def _to_response(record: CandidateModel):
    from app.models.schemas import CandidateResponse

    return CandidateResponse.model_validate(record)


def list_candidates(db: Session) -> list:
    records = db.query(CandidateModel).order_by(CandidateModel.full_name.asc()).all()
    return [_to_response(r) for r in records]


def get_candidate(db: Session, candidate_id: str):
    record = db.get(CandidateModel, candidate_id)
    if not record:
        return None
    return _to_response(record)


def create_candidate(db: Session, payload: CandidateCreate):
    record = CandidateModel(
        full_name=payload.full_name,
        headline=payload.headline,
        email=payload.email,
        phone=payload.phone,
        location=payload.location,
        website=payload.website,
        skills=payload.skills,
        summary=payload.summary,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)


def update_candidate(db: Session, candidate_id: str, payload: CandidateUpdate):
    record = db.get(CandidateModel, candidate_id)
    if not record:
        return None

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return _to_response(record)


def delete_candidate(db: Session, candidate_id: str) -> bool:
    record = db.get(CandidateModel, candidate_id)
    if not record:
        return False
    db.delete(record)
    db.commit()
    return True
