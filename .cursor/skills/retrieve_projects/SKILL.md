---
name: retrieve-projects
description: >-
  Builds vector search queries and retrieves relevant case studies from Pinecone
  via the FastAPI backend. Use for Proposal Studio, /retrieve, or before any
  grounded generation step.
---

# retrieve_projects

## Purpose

Find company case studies that best match an opportunity using embedding search. Retrieval is the mandatory step before cover letters, proposals, resumes, or questionnaires.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_title` | Recommended | Included in query text |
| `job_description` | Yes | Primary semantic signal |
| `top_k` | Optional | Default from `settings.top_k`; max 20 |
| `search_intent` | Optional | From `analyze_opportunity` (skills, domain, categories) |

## Output Format

**API:** `POST /retrieve` → `RetrieveResponse`

```json
{
  "matches": [
    {
      "case_study_id": "uuid",
      "project_name": "Healthcare Patient Portal",
      "relevance_score": 0.82,
      "domain": "Healthcare",
      "skills": ["Python", "FastAPI", "React"],
      "description_excerpt": "...",
      "outcomes_excerpt": "..."
    }
  ]
}
```

**Internal:** Pinecone match list → `rag.build_context_block(matches)` for LLM prompts.

## Rules

- **Search intent:** Combine title + description; optionally prepend intent keywords from analysis (domain, top skills).
- **Query text:** `f"{job_title}\n\n{job_description}"[:8000]` — see `rag.embed_and_query`.
- **Embedding:** `embed_text(..., task_type="RETRIEVAL_QUERY")` in `app/services/embeddings.py`.
- **Vector store:** Query only through `pinecone_store.query_vectors` — never from Streamlit or the extension.
- If zero matches, stop and tell the user to add case studies (Admin / seed) — do not generate content.
- Implementation: `app/services/rag.py`, route `app/routes/retrieve.py`.

## Examples

**Call (Python service):**
```python
matches = rag.embed_and_query(job_title, job_description, top_k=5)
context = rag.build_context_block(matches)
```

**HTTP:**
```http
POST /retrieve
{"job_title": "Backend Engineer", "job_description": "FastAPI, PostgreSQL...", "top_k": 5}
```

**Empty result:** Return matches `[]` and message: “No project case studies were retrieved.”
