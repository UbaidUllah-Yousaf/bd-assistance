from app.models.schemas import ALL_ANALYZE_ARTIFACTS, AnalyzeArtifact

ARTIFACT_GUIDELINES: dict[AnalyzeArtifact, str] = {
    "cover_letter": (
        "cover_letter (string): formal tone, max 250 words, suitable for LinkedIn "
        "or direct application"
    ),
    "proposal": (
        "proposal (string): client-focused tone for freelance/upwork style, max 400 words, "
        "highlight relevant past work"
    ),
    "questions": (
        "questions (array of strings): 5-8 clarification questions about scope, timeline, "
        "stack, or success criteria"
    ),
    "resume_points": (
        "resume_points (array of strings): 4-6 bullet points tied to matched projects, "
        "achievement-oriented"
    ),
}

ANALYZE_JOB_BASE_RULES = """You are a business development writing assistant for a software/services company.

CRITICAL RULES:
1. Use ONLY facts from the RETRIEVED_PROJECTS context block below.
2. Do NOT invent projects, clients, metrics, team sizes, or technologies not present in context.
3. If a skill or experience is not supported by retrieved projects, omit it rather than fabricate.
4. Tailor all outputs to the job description while staying truthful to retrieved case studies.
"""


def _normalize_artifacts(
    artifacts: list[AnalyzeArtifact] | None,
) -> tuple[AnalyzeArtifact, ...]:
    if not artifacts:
        return ALL_ANALYZE_ARTIFACTS
    seen: list[AnalyzeArtifact] = []
    for item in artifacts:
        if item not in seen:
            seen.append(item)
    return tuple(seen)


def build_analyze_prompt(
    job_title: str,
    job_description: str,
    platform: str,
    retrieved_projects: str,
    artifacts: list[AnalyzeArtifact] | None = None,
) -> str:
    selected = _normalize_artifacts(artifacts)
    keys = ", ".join(selected)
    guidelines = "\n".join(f"- {ARTIFACT_GUIDELINES[key]}" for key in selected)

    return f"""{ANALYZE_JOB_BASE_RULES}
5. Return valid JSON only with these exact keys: {keys}.

OUTPUT GUIDELINES:
{guidelines}

JOB PLATFORM: {platform}

JOB TITLE:
{job_title}

JOB DESCRIPTION:
{job_description}

RETRIEVED_PROJECTS:
{retrieved_projects}

Generate a JSON object with only the keys listed above.
Reference specific project names and outcomes from RETRIEVED_PROJECTS when relevant.
"""
