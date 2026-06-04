---
name: tailor-resume
description: >-
  Builds job-tailored resumes from retrieved projects and optional candidate
  profile. Use with POST /generate-resume, Resume Builder Streamlit page, or
  resume_points from analyze-job.
---

# tailor_resume

## Purpose

Assemble a resume that highlights the most relevant project experience and skills for a specific opportunity.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_title` | Yes | |
| `job_description` | Yes | |
| `platform` | Yes | `linkedin` or `upwork` |
| `retrieved_projects` | Yes | From RAG; ordered by `rank_projects` when possible |
| `candidate_name` | Optional | From candidates table |
| `candidate_headline` | Optional | |
| `candidate_skills` | Optional | Core list — include in Technical Skills |
| `candidate_summary` | Optional | Seed for Professional Summary |
| `top_k` | Optional | Retrieval depth for `/generate-resume` |

## Output Format

**API:** `GenerateResumeResponse`

```json
{
  "resume_markdown": "## Professional Summary\n...",
  "matched_projects": [
    {"project_name": "...", "relevance_score": 0.82, "domain": "...", "role": "..."}
  ]
}
```

**Markdown sections** (ATS format from `generate_resume.py`):

1. `## Professional Summary` — 2–3 sentences  
2. `## Work Experience` — `### Project Name | Role` + 2–4 hyphen bullets each  
3. `## Technical Skills` — comma-separated lines (candidate + project-evidenced skills only)  
4. `## Education` — “Details available upon request” unless in context  

**Streamlit:** all templates are ATS-standard (single column, plain skills); default `ats_standard`; export via `resume_export.markdown_to_ats_plain_text`.

**Short form:** `resume_points` array (4–6 bullets) from `/analyze-job`.

## Rules

- **Work Experience:** Only retrieved projects; at least one `###` per project when matches exist.
- **Technical Skills:** All `candidate_skills` when provided; add project skills only if in context.
- Do not invent employers, dates, or metrics.
- Prompt: `app/prompts/generate_resume.py`; service: `llm.generate_resume`.
- Retrieve before generate; show `matched_projects` in UI (Resume Builder).

## Examples

**Work Experience excerpt:**
```markdown
### Healthcare Patient Portal — Senior Backend Engineer
- Delivered HIPAA-compliant APIs with FastAPI and PostgreSQL
- Onboarded 50,000+ patients in year one per documented outcomes
```

**Summary:** “Backend engineer with Healthcare delivery experience (patient portals, FastAPI, AWS) aligned to your compliance-focused role.”

**Bad bullet:** “Increased revenue 200% at Acme” — not in `outcomes` for any retrieved project.
