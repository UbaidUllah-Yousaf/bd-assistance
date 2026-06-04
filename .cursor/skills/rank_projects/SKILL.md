---
name: rank-projects
description: >-
  Scores and orders retrieved case studies by vector relevance plus skill and
  domain overlap. Use after retrieve_projects and before validate_rag_context or
  generation.
---

# rank_projects

## Purpose

Turn raw retrieval matches into an ordered shortlist so generation uses the most relevant experience first.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `matches` | Yes | From `retrieve_projects` (`RetrieveMatch` or Pinecone hits) |
| `required_skills` | Optional | From `analyze_opportunity` |
| `domain` | Optional | Target opportunity domain |
| `top_n` | Optional | How many projects to pass to generation (default: all retrieved) |

## Output Format

```json
{
  "ranked_projects": [
    {
      "project_name": "Healthcare Patient Portal",
      "relevance_score": 0.82,
      "skill_match_score": 0.75,
      "domain_match": true,
      "composite_score": 0.79,
      "rank": 1
    }
  ]
}
```

Use `ranked_projects` order when building `RETRIEVED_PROJECTS` context (most relevant first).

## Rules

- **Base score:** Pinecone `relevance_score` (cosine similarity) — primary signal in `MatchedProject`.
- **Skill match:** Count overlap between `required_skills` and case study `skills` (case-insensitive); normalize to 0–1.
- **Domain match:** +boost if case study `domain` equals or closely matches opportunity domain; no boost if unknown.
- **Composite:** e.g. `0.6 * relevance_score + 0.25 * skill_match_score + 0.15 * domain_boost` (document formula if you change weights).
- Do not add projects that were not retrieved; do not invent scores for missing case studies.
- Prefer re-ranking retrieved metadata only; persistence layer is `retrieve_relevant_projects_from_matches` in `rag.py`.

## Examples

**Retrieved:** Portal (Healthcare, skills: Python, FastAPI) — score 0.80  
**Opportunity:** Healthcare API, skills: Python, FastAPI, HIPAA  

→ Rank 1: high `relevance_score`, `domain_match: true`, strong skill overlap.

**Retrieved:** E-Commerce microservices — score 0.78  
**Opportunity:** Healthcare portal  

→ Lower `domain_match`; may rank below a 0.72 Healthcare project with better skill overlap.

**Output (top 2):** Pass ordered list into `build_context_block` / `validate_rag_context`.
