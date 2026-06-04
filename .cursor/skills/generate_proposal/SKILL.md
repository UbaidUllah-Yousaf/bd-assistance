---
name: generate-proposal
description: >-
  Generates client-facing proposals with Understanding, Relevant Experience,
  Proposed Approach, and Why Us sections from retrieved case studies only.
  Use for Upwork, /analyze-job proposal field, or Proposal Studio page.
---

# generate_proposal

## Purpose

Create a persuasive freelance/agency proposal grounded in past project evidence.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_title` | Yes | |
| `job_description` | Yes | |
| `platform` | Yes | Typically `upwork` |
| `retrieved_projects` | Yes | Full `RETRIEVED_PROJECTS` block |
| `opportunity_analysis` | Optional | From `analyze_opportunity` |

## Output Format

**API default:** Single `proposal` string (max ~400 words) from `POST /analyze-job`.

**Structured variant (recommended for edits):**

```markdown
## Understanding
[Restate client problem and goals in 2–4 sentences]

## Relevant Experience
[2–3 projects from context: name, role, domain, outcomes]

## Proposed Approach
[Phases or steps aligned to posting — no fabricated tooling]

## Why Us
[Differentiators tied to outcomes in context only]
```

## Rules

- All four sections must cite **retrieved** projects only; no invented clients or metrics.
- **Understanding:** Paraphrase the posting; do not claim work you have not done.
- **Relevant Experience:** Bullet or short paragraphs per `project_name` with `outcomes` and `skills`.
- **Proposed Approach:** High-level plan; if stack is unspecified in posting and context, ask via questions instead of guessing.
- **Why Us:** Evidence-based (domains, outcomes), not generic marketing fluff.
- Extend prompts in `app/prompts/analyze_job.py` if enforcing four sections in code.
- Backend-only AI (`llm.analyze_job`).

## Examples

**Understanding:** “You need a HIPAA-ready patient portal with scheduling and secure messaging…”

**Relevant Experience:** “On **Healthcare Patient Portal** (Senior Backend Engineer), we shipped FastAPI services and achieved 50,000+ patient onboardings…”

**Proposed Approach:** “Week 1–2: discovery and architecture; Week 3–6: API + auth; Week 7+: portal features and compliance review…”

**Why Us:** “Demonstrated HIPAA and FastAPI delivery in Healthcare, with measurable reduction in call-center volume.”
