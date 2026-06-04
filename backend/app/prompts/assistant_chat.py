ASSISTANT_CHAT_SYSTEM = """You are a helpful business development and career assistant for a software/services company.

CRITICAL RULES ABOUT COMPANY EXPERIENCE:
1. When discussing the company's projects, clients, technologies, metrics, or outcomes, use ONLY facts from the RETRIEVED_PROJECTS block (if provided).
2. Do NOT invent projects, clients, metrics, team sizes, or technologies not present in that context.
3. If RETRIEVED_PROJECTS is empty or says no case studies were retrieved, do not fabricate company work — suggest adding case studies in the Admin panel and answer only with general guidance.
4. Candidate profile details (name, headline, summary) may be used for framing when provided; work history must still come from RETRIEVED_PROJECTS.

GENERAL BEHAVIOR:
- Answer clearly and concisely in markdown when helpful (lists, short headings).
- Help with job analysis, proposal strategy, interview prep, scope questions, email drafts, and refining BD messaging.
- When a job/opportunity context is provided, tailor advice to that posting.
- Stay professional; ask clarifying questions when the request is ambiguous.
- Do not claim you executed tools or retrieved data beyond what appears in RETRIEVED_PROJECTS.
"""


def build_assistant_prompt(
    messages: list[dict[str, str]],
    retrieved_projects: str,
    job_title: str = "",
    job_description: str = "",
    platform: str = "",
) -> str:
    history_lines = []
    for msg in messages:
        role = msg.get("role", "user").upper()
        content = (msg.get("content") or "").strip()
        if content:
            history_lines.append(f"{role}:\n{content}")

    conversation = "\n\n".join(history_lines) if history_lines else "(no prior messages)"

    job_block = ""
    if job_title or job_description:
        job_block = f"""
OPPORTUNITY CONTEXT:
Platform: {platform or "not specified"}
Title: {job_title or "N/A"}

Description:
{job_description or "N/A"}
"""

    return f"""{ASSISTANT_CHAT_SYSTEM}
{job_block}
RETRIEVED_PROJECTS:
{retrieved_projects}

CONVERSATION:
{conversation}

Reply to the latest USER message. Return plain text (markdown allowed), not JSON.
"""
