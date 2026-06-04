from app.config import settings
from app.models.schemas import MatchedProject, RetrieveMatch
from app.services import embeddings, pinecone_store


def embed_and_query(
    job_title: str,
    job_description: str,
    top_k: int | None = None,
) -> list:
    query_text = f"{job_title}\n\n{job_description}"[:8000]
    query_embedding = embeddings.embed_text(query_text, task_type="RETRIEVAL_QUERY")
    k = top_k if top_k is not None else settings.top_k
    return pinecone_store.query_vectors(query_embedding, top_k=k)


def retrieve_relevant_projects(job_title: str, job_description: str) -> list[MatchedProject]:
    matches = embed_and_query(job_title, job_description)
    return retrieve_relevant_projects_from_matches(matches)


def retrieve_matches_detail(
    job_title: str,
    job_description: str,
    top_k: int | None = None,
) -> list[RetrieveMatch]:
    matches = embed_and_query(job_title, job_description, top_k=top_k)
    results: list[RetrieveMatch] = []
    for match in matches:
        metadata = match.get("metadata") or {}
        skills_raw = metadata.get("skills", "")
        skills = (
            [s.strip() for s in skills_raw.split(",") if s.strip()]
            if isinstance(skills_raw, str)
            else list(skills_raw or [])
        )
        results.append(
            RetrieveMatch(
                case_study_id=metadata.get("case_study_id", ""),
                project_name=metadata.get("project_name", "Unknown"),
                relevance_score=round(float(match.get("score", 0)), 4),
                domain=metadata.get("domain", ""),
                skills=skills,
                description_excerpt=(metadata.get("description", "") or "")[:500],
                outcomes_excerpt=(metadata.get("outcomes", "") or "")[:500],
            )
        )
    return results


def retrieve_relevant_projects_from_matches(matches: list) -> list[MatchedProject]:
    projects: list[MatchedProject] = []
    for match in matches:
        metadata = match.get("metadata") or {}
        projects.append(
            MatchedProject(
                project_name=metadata.get("project_name", "Unknown"),
                relevance_score=round(float(match.get("score", 0)), 4),
                domain=metadata.get("domain", ""),
                role=metadata.get("role", ""),
            )
        )
    return projects


def build_context_block(matches: list) -> str:
    if not matches:
        return "No project case studies were retrieved."

    blocks = []
    for i, match in enumerate(matches, start=1):
        metadata = match.get("metadata") or {}
        skills = metadata.get("skills", "")
        blocks.append(
            f"### Project {i}: {metadata.get('project_name', 'Unknown')}\n"
            f"- Domain: {metadata.get('domain', 'N/A')}\n"
            f"- Role: {metadata.get('role', 'N/A')}\n"
            f"- Skills: {skills}\n"
            f"- Description: {metadata.get('description', '')}\n"
            f"- Outcomes: {metadata.get('outcomes', '')}"
        )
    return "\n\n".join(blocks)
