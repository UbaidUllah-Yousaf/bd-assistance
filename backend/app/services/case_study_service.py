from sqlalchemy.orm import Session

from app.models.db import CaseStudyModel
from app.models.schemas import CaseStudyCreate, CaseStudyUpdate
from app.services import embeddings, pinecone_store


def _to_response(record: CaseStudyModel):
    from app.models.schemas import CaseStudyResponse

    return CaseStudyResponse.model_validate(record)


def list_case_studies(db: Session) -> list:
    records = db.query(CaseStudyModel).order_by(CaseStudyModel.updated_at.desc()).all()
    return [_to_response(r) for r in records]


def get_case_study(db: Session, case_study_id: str):
    record = db.get(CaseStudyModel, case_study_id)
    if not record:
        return None
    return _to_response(record)


def _sync_to_pinecone(record: CaseStudyModel) -> None:
    embedding_text = embeddings.build_embedding_text(
        record.project_name,
        record.description,
        record.skills or [],
        record.domain,
        record.outcomes,
        record.role,
    )
    record.embedding_text = embedding_text
    vector = embeddings.embed_text(embedding_text)
    vector_id = record.pinecone_id or record.id
    record.pinecone_id = vector_id

    pinecone_store.upsert_vector(
        vector_id=vector_id,
        embedding=vector,
        metadata={
            "case_study_id": record.id,
            "project_name": record.project_name,
            "domain": record.domain,
            "role": record.role,
            "skills": ", ".join(record.skills or []),
            "description": record.description[:1000],
            "outcomes": record.outcomes[:1000],
        },
    )


def create_case_study(db: Session, payload: CaseStudyCreate):
    record = CaseStudyModel(
        project_name=payload.project_name,
        description=payload.description,
        skills=payload.skills,
        domain=payload.domain,
        outcomes=payload.outcomes,
        role=payload.role,
        pinecone_id="",
    )
    db.add(record)
    db.flush()
    record.pinecone_id = record.id
    _sync_to_pinecone(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)


def update_case_study(db: Session, case_study_id: str, payload: CaseStudyUpdate):
    record = db.get(CaseStudyModel, case_study_id)
    if not record:
        return None

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(record, key, value)

    _sync_to_pinecone(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)


def bulk_create_case_studies(db: Session, items: list[CaseStudyCreate]) -> tuple[list, list[str]]:
    created = []
    errors: list[str] = []
    for i, payload in enumerate(items):
        try:
            created.append(create_case_study(db, payload))
        except Exception as exc:
            errors.append(f"Row {i + 1} ({payload.project_name}): {exc}")
    return created, errors


def delete_case_study(db: Session, case_study_id: str) -> bool:
    record = db.get(CaseStudyModel, case_study_id)
    if not record:
        return False

    if record.pinecone_id:
        pinecone_store.delete_vector(record.pinecone_id)

    db.delete(record)
    db.commit()
    return True
