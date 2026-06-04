---
name: validate-rag-context
description: >-
  Verifies retrieved case studies are relevant enough before cover letters,
  proposals, resumes, or questions. Use after retrieve_projects/rank_projects
  and before any LLM generation.
---

# validate_rag_context

## Purpose

Gate generation so low-quality or empty retrieval does not produce fabricated experience.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `matches` | Yes | `RetrieveMatch` list or Pinecone results |
| `job_description` | Yes | |
| `required_skills` | Optional | From `analyze_opportunity` |
| `domain` | Optional | Target domain |
| `min_relevance_score` | Optional | Suggested floor: 0.55–0.65 (tune per index) |
| `min_matches` | Optional | Default: 1 |

## Output Format

```json
{
  "valid": true,
  "reason": "3 projects above relevance threshold with domain overlap",
  "approved_projects": ["Healthcare Patient Portal", "E-Commerce Platform Modernization"],
  "rejected_projects": [],
  "context_block": "### Project 1: ..."
}
```

| `valid` | Action |
|---------|--------|
| `false` | Return user-facing error; **do not** call LLM (mirror `llm.py` empty-match paths) |
| `true` | Pass `context_block` to `build_*_prompt` functions |

## Rules

- **Empty matches:** `valid: false` — “Add project case studies in Admin before generating.”
- **Relevance:** Flag matches below `min_relevance_score` unless skill/domain overlap is strong.
- **Domain drift:** Reject or deprioritize projects whose `domain` conflicts with opportunity unless skills strongly match.
- **Hallucination guard:** If no project supports a claimed skill in generation, validation failed upstream — tighten retrieval or add case studies.
- Approved list only goes into `RETRIEVED_PROJECTS`; never pad with unretrieved projects.
- Streamlit/extension: display `matched_projects` / RAG expander for transparency.

## Examples

**Pass:** 3 matches, scores 0.78 / 0.71 / 0.68, Healthcare posting + Healthcare portal in top match.

```json
{"valid": true, "approved_projects": ["Healthcare Patient Portal", "..."]}
```

**Fail:** Empty `matches` after query.

```json
{
  "valid": false,
  "reason": "No case studies in knowledge base match this job description",
  "approved_projects": []
}
```

**Fail:** Top score 0.42, FinTech job, only unrelated SaaS dashboard retrieved.

```json
{
  "valid": false,
  "reason": "Retrieved projects lack sufficient relevance; add or refine case studies for this domain",
  "approved_projects": []
}
```

**Then:** User adds case studies via `generate_case_study` + `create_embedding_record`, re-runs `retrieve_projects`.
