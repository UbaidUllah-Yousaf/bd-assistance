---
name: generate-case-study
description: >-
  Converts raw project notes into structured case studies with six required
  fields. Use for Admin knowledge base, bulk import JSON, or seed data.
---

# generate_case_study

## Purpose

Transform unstructured project notes into a normalized case study record suitable for SQLite, API storage, and Pinecone sync.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `raw_notes` | Yes | Emails, SOW excerpts, bullet dumps, or interview notes |
| `project_name` | Optional | Infer if missing; must be unique in KB |
| `hints` | Optional | Known domain, role, or stack |

## Output Format

`CaseStudyCreate`-compatible JSON:

```json
{
  "project_name": "Healthcare Patient Portal",
  "description": "Built HIPAA-compliant portal with scheduling, secure messaging, and records access using FastAPI and React on AWS.",
  "skills": ["Python", "FastAPI", "React", "AWS", "PostgreSQL", "HIPAA"],
  "domain": "Healthcare",
  "outcomes": "50,000+ patients onboarded; 30% reduction in call-center volume; SOC 2 Type II alignment.",
  "role": "Senior Backend Engineer"
}
```

Persist via `POST /case-studies` or Admin UI; triggers `_sync_to_pinecone` in `case_study_service.py`.

## Rules

- All **six fields** required with meaningful content (`case-study-schema` rule).
- **Do not** leave skills only inside `description` — extract to `skills` array.
- **description:** Scope, architecture, and delivery approach (2–6 sentences).
- **outcomes:** Quantified or concrete business/technical results.
- **domain:** Single primary vertical.
- **role:** Your company’s role on the project.
- No unstructured `notes` field; no fabricated clients or metrics not supported by `raw_notes`.
- After create, embedding is built automatically — do not skip fields needed for RAG.

## Examples

**Raw notes:** “2023 portal, python api, react, aws, hipaa, 50k users, less calls to support, I was lead backend”

**Output:**
```json
{
  "project_name": "Healthcare Patient Portal",
  "description": "HIPAA-compliant patient portal with scheduling and secure messaging; FastAPI backend and React frontend on AWS.",
  "skills": ["Python", "FastAPI", "React", "AWS", "HIPAA"],
  "domain": "Healthcare",
  "outcomes": "50,000+ users onboarded; measurable reduction in support call volume.",
  "role": "Lead Backend Engineer"
}
```

**Bad:** One-field blob in `description` with empty `skills`, `domain`, `outcomes`, `role`.
