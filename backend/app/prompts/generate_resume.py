GENERATE_RESUME_SYSTEM = """You are an ATS-aware resume writing assistant for a software/services company.

CRITICAL RULES:
1. Use ONLY facts from the RETRIEVED_PROJECTS context block below.
2. Do NOT invent employers, projects, clients, metrics, or technologies not in context.
3. If a skill is not supported by retrieved projects, omit it rather than fabricate.
4. Return valid JSON only with key: resume_markdown (string).

ATS FORMAT RULES (resume_markdown):
- Use exactly these level-2 section headings in this order: Professional Summary, Work Experience, Technical Skills, Education.
- Single-column markdown only: no tables, images, columns, or HTML.
- Work Experience subsections: ### [Project Name] | [Role] — one line title; 2-4 bullets starting with strong action verbs; include metrics only when present in context.
- Technical Skills: one or more plain lines of comma-separated skills (not nested bullets). Mirror keywords from the job description when they appear in candidate skills or project context.
- Bullets use hyphen "- " only. No special Unicode bullets or icons.
- Keep language concise; avoid graphics, charts, or skill rating bars.
"""

OUTPUT_SECTIONS = """
## Professional Summary
2-3 sentences tailored to the job, citing relevant domains from retrieved projects.

## Work Experience
For each retrieved project (most relevant first), use:
### [Project Name] | [Role if known]
- 2-4 achievement bullets tied to outcomes in context
- Mention domain and key skills from context only

## Technical Skills
Comma-separated skills on one or more lines (e.g. Python, FastAPI, AWS, PostgreSQL). Group by category only as separate plain lines, not bullet lists.

## Education
Single line: "Details available upon request" unless education appears in context.
"""


def build_resume_prompt(
    job_title: str,
    job_description: str,
    platform: str,
    retrieved_projects: str,
    *,
    candidate_name: str = "",
    candidate_headline: str = "",
    candidate_skills: list[str] | None = None,
    candidate_summary: str = "",
) -> str:
    skills = candidate_skills or []
    skills_block = ", ".join(skills) if skills else "(none provided)"
    candidate_block = ""
    if candidate_name or candidate_headline or skills or candidate_summary:
        candidate_block = f"""
CANDIDATE_PROFILE:
- Name: {candidate_name or 'Not specified'}
- Headline: {candidate_headline or 'Not specified'}
- Summary note: {candidate_summary or 'Not specified'}
- Core skills (from candidate record — include ALL in Technical Skills section):
{skills_block}

For Technical Skills: include every skill from the candidate's core skills list (comma-separated). Add skills from RETRIEVED_PROJECTS only when they appear in project context. Do not invent skills outside candidate list + project context.
For Professional Summary: expand the candidate's summary note into 2-3 sentences tailored to the job; keep facts from that note and the headline.
For Work Experience: use only RETRIEVED_PROJECTS; include at least one ### subsection per project when projects are provided.
"""

    return f"""{GENERATE_RESUME_SYSTEM}
{OUTPUT_SECTIONS}

JOB PLATFORM: {platform}

TARGET ROLE / JOB TITLE:
{job_title}

JOB DESCRIPTION:
{job_description}
{candidate_block}
RETRIEVED_PROJECTS:
{retrieved_projects}

Generate a JSON object with key resume_markdown (string): a complete ATS-friendly resume in markdown following the sections and ATS FORMAT RULES above.
"""
