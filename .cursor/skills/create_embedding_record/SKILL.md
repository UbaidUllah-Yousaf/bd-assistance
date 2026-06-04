---
name: create-embedding-record
description: >-
  Builds embedding-ready text and vector metadata from structured case studies.
  Use when creating or updating knowledge-base records synced to Pinecone.
---

# create_embedding_record

## Purpose

Produce consistent `embedding_text` and Pinecone metadata so retrieval matches job descriptions accurately.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `project_name` | Yes | |
| `description` | Yes | |
| `skills` | Yes | `list[str]` |
| `domain` | Yes | |
| `outcomes` | Yes | |
| `role` | Yes | |
| `case_study_id` | Optional | Set on upsert |

## Output Format

**1. Embedding text** (`embeddings.build_embedding_text`):

```text
Project: {project_name}
Domain: {domain}
Role: {role}
Skills: {comma-separated skills}
Description: {description}
Outcomes: {outcomes}
```

**2. Vector record** (Pinecone upsert via `case_study_service._sync_to_pinecone`):

```json
{
  "id": "{pinecone_id}",
  "values": "[768-dim embedding]",
  "metadata": {
    "case_study_id": "uuid",
    "project_name": "...",
    "description": "...",
    "domain": "...",
    "role": "...",
    "outcomes": "...",
    "skills": "Python, FastAPI, React"
  }
}
```

**3. DB field:** `CaseStudyModel.embedding_text` stores the same text for re-sync.

## Rules

- Use `embed_text(embedding_text, task_type="RETRIEVAL_DOCUMENT")` for index documents.
- Truncate embedding input to **8000** characters (`embeddings.embed_text`).
- Metadata must include all fields `rag.build_context_block` reads.
- Store `skills` in metadata as comma-separated string for Pinecone compatibility.
- Never embed unstructured blobs; always start from the six-field schema.
- Implementation: `app/services/embeddings.py`, `app/services/case_study_service.py`, `pinecone_store.upsert_vector`.

## Examples

**Input (structured case study):** FinTech mobile app fields from `sample_case_studies.json`.

**embedding_text:**
```text
Project: FinTech Mobile Banking App
Domain: FinTech
Role: Mobile Tech Lead
Skills: React Native, Node.js, Plaid, Stripe, MongoDB, Redis
Description: Cross-platform banking app with real-time notifications...
Outcomes: 4.8 App Store rating; $2M+ monthly transaction volume...
```

**Query side:** Job postings use `RETRIEVAL_QUERY` in `rag.embed_and_query` — do not mix task types on upsert vs query.
