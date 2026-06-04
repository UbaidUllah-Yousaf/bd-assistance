---
name: generate-questions
description: >-
  Creates clarification questions about scope, stack, timeline, and success
  criteria for opportunities with missing requirements. Use with /analyze-job
  questions field or BD discovery calls.
---

# generate_questions

## Purpose

Surface gaps in the posting so the team can qualify the opportunity before committing in a proposal.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_description` | Yes | |
| `job_title` | Recommended | |
| `retrieved_projects` | Yes | Shows what you *can* deliver; questions fill what is *unclear* |
| `opportunity_analysis` | Optional | Skills/domain gaps from `analyze_opportunity` |

## Output Format

**API:** `questions: list[str]` in `AnalyzeJobResponse` (5–8 items per `analyze_job` prompt).

```json
{
  "questions": [
    "What is the target launch date and milestone breakdown?",
    "Which cloud provider and compliance frameworks apply (e.g. HIPAA, SOC 2)?",
    "Is the engagement fixed-price, T&M, or retainer?"
  ]
}
```

Each question should be one clear sentence, client-ready.

## Rules

- Focus on **missing** requirements: scope boundaries, integrations, team model, budget, timeline, success metrics, access/security.
- Do not ask about experience you already prove with retrieved projects unless confirming fit.
- Do not invent answers inside questions.
- Avoid duplicate or vague questions (“Can you share more?”).
- Prompt source: `app/prompts/analyze_job.py` (`questions` key).

## Examples

**Posting gap:** No mention of mobile vs web.

→ “Should deliverables include native mobile apps, responsive web only, or both?”

**Posting gap:** “Build an AI feature” without data sources.

→ “What document types and volumes should the pipeline process, and what accuracy SLA do you expect?”

**Posting gap:** Unclear ownership.

→ “Will we integrate with an existing team’s codebase, or greenfield with your DevOps standards?”

**Bad:** “Do you want someone with Python experience?” — already evidenced by retrieved Healthcare portal project.
