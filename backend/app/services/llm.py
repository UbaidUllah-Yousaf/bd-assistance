import json
import re

from app.models.schemas import (
    AnalyzeArtifact,
    AnalyzeJobRequest,
    AnalyzeJobResponse,
    AssistantChatRequest,
    AssistantChatResponse,
    GenerateResumeRequest,
    GenerateResumeResponse,
    LLMAnalyzeOutput,
    LLMResumeOutput,
)
from app.prompts.analyze_job import _normalize_artifacts
from app.prompts.analyze_job import build_analyze_prompt
from app.prompts.assistant_chat import build_assistant_prompt
from app.prompts.generate_resume import build_resume_prompt
from app.services import rag
from app.services.gemini_generate import generate_content


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    return json.loads(cleaned)


def _empty_response(
    message: str,
    artifacts: tuple[AnalyzeArtifact, ...],
) -> AnalyzeJobResponse:
    fields: dict = {"matched_projects": [], "generated": list(artifacts)}
    for key in artifacts:
        if key in ("questions", "resume_points"):
            fields[key] = [message]
        else:
            fields[key] = message
    return AnalyzeJobResponse(**fields)


def _build_analyze_response(
    llm_output: LLMAnalyzeOutput,
    matched_projects: list,
    artifacts: tuple[AnalyzeArtifact, ...],
) -> AnalyzeJobResponse:
    fields: dict = {
        "matched_projects": matched_projects,
        "generated": list(artifacts),
    }
    for key in artifacts:
        fields[key] = getattr(llm_output, key)
    return AnalyzeJobResponse(**fields)


def analyze_job(payload: AnalyzeJobRequest) -> AnalyzeJobResponse:
    artifacts = _normalize_artifacts(payload.artifacts)
    matches = rag.embed_and_query(payload.job_title, payload.job_description)
    matched_projects = rag.retrieve_relevant_projects_from_matches(matches)

    if not matches:
        msg = (
            "No company case studies found. Add project case studies in the Streamlit "
            "Admin page before generating proposals."
        )
        return _empty_response(msg, artifacts)

    context = rag.build_context_block(matches)
    prompt = build_analyze_prompt(
        job_title=payload.job_title,
        job_description=payload.job_description,
        platform=payload.platform,
        retrieved_projects=context,
        artifacts=list(artifacts),
    )

    response = generate_content(
        contents=prompt,
        temperature=0.4,
        response_mime_type="application/json",
    )

    raw = response.text or "{}"
    parsed = _extract_json(raw)
    llm_output = LLMAnalyzeOutput.model_validate(parsed)

    return _build_analyze_response(llm_output, matched_projects, artifacts)


def _empty_resume_response(message: str) -> GenerateResumeResponse:
    return GenerateResumeResponse(resume_markdown=message, matched_projects=[])


def generate_resume(payload: GenerateResumeRequest) -> GenerateResumeResponse:
    matches = rag.embed_and_query(
        payload.job_title,
        payload.job_description,
        top_k=payload.top_k,
    )
    matched_projects = rag.retrieve_relevant_projects_from_matches(matches)

    if not matches:
        msg = (
            "No company case studies found. Add project case studies via the admin panel "
            "or Streamlit Admin before generating a resume."
        )
        return _empty_resume_response(msg)

    context = rag.build_context_block(matches)
    prompt = build_resume_prompt(
        job_title=payload.job_title,
        job_description=payload.job_description,
        platform=payload.platform,
        retrieved_projects=context,
        candidate_name=payload.candidate_name,
        candidate_headline=payload.candidate_headline,
        candidate_skills=payload.candidate_skills,
        candidate_summary=payload.candidate_summary,
    )

    response = generate_content(
        contents=prompt,
        temperature=0.4,
        response_mime_type="application/json",
    )

    raw = response.text or "{}"
    parsed = _extract_json(raw)
    llm_output = LLMResumeOutput.model_validate(parsed)

    return GenerateResumeResponse(
        resume_markdown=llm_output.resume_markdown,
        matched_projects=matched_projects,
    )


def _last_user_message(messages: list) -> str:
    for msg in reversed(messages):
        if msg.role == "user":
            return msg.content.strip()
    return messages[-1].content.strip()


def assistant_chat(payload: AssistantChatRequest) -> AssistantChatResponse:
    last_user = _last_user_message(payload.messages)
    matched_projects: list = []
    context = "RAG disabled for this request. Do not invent company project details."

    if payload.use_rag:
        rag_title = payload.job_title.strip() or "General inquiry"
        rag_desc = payload.job_description.strip()
        if rag_desc:
            rag_desc = f"{rag_desc}\n\nUser question:\n{last_user}"
        else:
            rag_desc = last_user

        matches = rag.embed_and_query(rag_title, rag_desc)
        matched_projects = rag.retrieve_relevant_projects_from_matches(matches)
        context = (
            rag.build_context_block(matches)
            if matches
            else (
                "No project case studies were retrieved. Add case studies in the "
                "Streamlit Admin page before citing company experience."
            )
        )

    prompt = build_assistant_prompt(
        messages=[m.model_dump() for m in payload.messages],
        retrieved_projects=context,
        job_title=payload.job_title,
        job_description=payload.job_description,
        platform=payload.platform,
    )

    response = generate_content(contents=prompt, temperature=0.5)

    reply = (response.text or "").strip()
    if not reply:
        reply = "I could not generate a response. Please try again."

    return AssistantChatResponse(reply=reply, matched_projects=matched_projects)
