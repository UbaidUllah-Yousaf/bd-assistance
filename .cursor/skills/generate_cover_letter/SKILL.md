---
name: generate-cover-letter
description: >-
  Writes professional, job-tailored cover letters using only retrieved case
  studies. Use for LinkedIn applications, /analyze-job cover_letter field, or
  BD Assistant sidebar.
---

# generate_cover_letter

## Purpose

Produce a formal cover letter that connects the opportunity to **verified** company project experience.

## Inputs

| Input | Required | Notes |
|-------|----------|-------|
| `job_title` | Yes | |
| `job_description` | Yes | |
| `platform` | Yes | `linkedin` or `upwork` |
| `retrieved_projects` | Yes | `rag.build_context_block(matches)` — never empty for generation |
| `validated_context` | Recommended | After `validate_rag_context` |

## Output Format

**Standalone:** Markdown or plain text string.

**API (`POST /analyze-job`):** JSON field `cover_letter` inside `AnalyzeJobResponse`.

| Constraint | Value |
|------------|-------|
| Tone | Professional, direct |
| Length | Max ~250 words |
| Citations | Name specific `project_name` and `outcomes` from context |

## Rules

- Use **only** facts from `RETRIEVED_PROJECTS` (see `case-study-grounding` rule).
- Do not invent employers, clients, metrics, or technologies.
- Omit unsupported claims rather than fabricate.
- Prompts live in `app/prompts/analyze_job.py`; generation in `app/services/llm.py` — do not hardcode prompts in routes.
- Call `retrieve_projects` first; abort if no matches.

## Examples

**Context excerpt:**
```text
### Project 1: Healthcare Patient Portal
- Domain: Healthcare
- Outcomes: 50,000+ patients onboarded...
```

**Output (excerpt):**
```text
Dear Hiring Manager,

We delivered a HIPAA-compliant Healthcare Patient Portal using Python and FastAPI,
onboarding 50,000+ patients in the first year. That experience aligns closely with
your backend role and compliance requirements...

Sincerely,
[Company]
```

**Bad:** “We led a 20-person team at Fortune 500 BankCo” — not in retrieved context.
