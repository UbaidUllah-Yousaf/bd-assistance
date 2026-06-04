---
name: analyze-opportunity
description: >-
  Extracts required skills, domain, project type, and recommended case-study
  categories from a job or RFP. Use before RAG retrieval, proposal generation,
  or when parsing LinkedIn/Upwork opportunity text.
---

# analyze_opportunity

## Purpose

Parse a business opportunity (job posting, RFP, or project brief) into structured signals that drive retrieval and generation. This step is **analysis only** — no cover letters, proposals, or invented experience.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_title` | Yes | Role or project title |
| `job_description` | Yes | Full posting text (truncate to ~8000 chars if needed) |
| `platform` | Optional | `linkedin` or `upwork` — affects tone downstream |

## Output Format

Return a JSON object (or equivalent structured block):

```json
{
  "required_skills": ["Python", "FastAPI", "AWS"],
  "domain": "Healthcare",
  "project_type": "greenfield API",
  "recommended_categories": ["HIPAA-compliant web apps", "patient portals", "backend modernization"]
}
```

| Field | Description |
|-------|-------------|
| `required_skills` | Explicit or strongly implied technologies and competencies |
| `domain` | Industry vertical (e.g. FinTech, E-Commerce, SaaS) |
| `project_type` | Nature of work: migration, MVP, integration, maintenance, etc. |
| `recommended_categories` | 2–5 labels matching knowledge-base case studies for retrieval |

## Rules

- Extract only what the posting supports; use `"unknown"` or empty lists when unclear.
- Do not invent client names, budgets, or team details not in the text.
- Map vague terms to concrete skills (e.g. “modern stack” → list candidates only if implied).
- `recommended_categories` should align with `domain` and `skills` fields in case studies (`case-study-schema` rule).
- Run this **before** `retrieve_projects`; AI execution stays in `backend/app/`, not the Chrome extension.

## Examples

**Input (excerpt):** “Senior Python engineer — build HIPAA-compliant patient portal, FastAPI + React, AWS.”

**Output:**
```json
{
  "required_skills": ["Python", "FastAPI", "React", "AWS", "HIPAA"],
  "domain": "Healthcare",
  "project_type": "greenfield web application",
  "recommended_categories": ["patient portals", "HIPAA compliance", "FastAPI backends"]
}
```

**Input (excerpt):** “Upwork: migrate monolith e-commerce to microservices.”

**Output:**
```json
{
  "required_skills": ["Microservices", "Node.js", "message queues", "PostgreSQL"],
  "domain": "E-Commerce",
  "project_type": "architecture migration",
  "recommended_categories": ["e-commerce modernization", "microservices", "event-driven systems"]
}
```
