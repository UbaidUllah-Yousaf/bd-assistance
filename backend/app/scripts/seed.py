"""Seed case studies and candidates from data/*.json into SQLite (and Pinecone for case studies)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from app.models.db import SessionLocal, init_db
from app.models.schemas import CandidateCreate, CaseStudyCreate
from app.services import candidate_service, case_study_service

_DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data"


def _seed_case_studies(db) -> int:
    data_path = _DATA_DIR / "sample_case_studies.json"
    if not data_path.exists():
        print(f"Sample case studies not found: {data_path}")
        return 0

    with open(data_path, encoding="utf-8") as f:
        items = json.load(f)

    created = 0
    existing = {r.project_name for r in case_study_service.list_case_studies(db)}
    for item in items:
        if item["project_name"] in existing:
            print(f"Skipping case study (exists): {item['project_name']}")
            continue
        case_study_service.create_case_study(db, CaseStudyCreate(**item))
        created += 1
        print(f"Created case study: {item['project_name']}")
    return created


def _seed_candidates(db) -> int:
    data_path = _DATA_DIR / "sample_candidates.json"
    if not data_path.exists():
        print(f"Sample candidates not found: {data_path}")
        return 0

    with open(data_path, encoding="utf-8") as f:
        items = json.load(f)

    created = 0
    existing = {r.full_name for r in candidate_service.list_candidates(db)}
    for item in items:
        if item["full_name"] in existing:
            print(f"Skipping candidate (exists): {item['full_name']}")
            continue
        candidate_service.create_candidate(db, CandidateCreate(**item))
        created += 1
        print(f"Created candidate: {item['full_name']}")
    return created


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        cs_count = _seed_case_studies(db)
        cand_count = _seed_candidates(db)
    finally:
        db.close()

    print(f"\nDone. Created {cs_count} case study(ies), {cand_count} candidate(s).")


if __name__ == "__main__":
    main()
