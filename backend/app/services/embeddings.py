from google import genai
from google.genai import types

from app.config import settings

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def build_embedding_text(
    project_name: str,
    description: str,
    skills: list[str],
    domain: str,
    outcomes: str,
    role: str,
) -> str:
    skills_text = ", ".join(skills) if skills else "N/A"
    return (
        f"Project: {project_name}\n"
        f"Domain: {domain}\n"
        f"Role: {role}\n"
        f"Skills: {skills_text}\n"
        f"Description: {description}\n"
        f"Outcomes: {outcomes}"
    )


def embed_text(text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> list[float]:
    client = get_client()
    truncated = text[:8000]
    result = client.models.embed_content(
        model=settings.gemini_embedding_model,
        contents=truncated,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=settings.embedding_dimension,
        ),
    )
    return list(result.embeddings[0].values)
