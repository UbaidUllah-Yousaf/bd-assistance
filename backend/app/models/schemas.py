from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CaseStudyCreate(BaseModel):
    project_name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    skills: list[str] = Field(default_factory=list)
    domain: str = ""
    outcomes: str = ""
    role: str = ""


class CaseStudyUpdate(BaseModel):
    project_name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, min_length=1)
    skills: list[str] | None = None
    domain: str | None = None
    outcomes: str | None = None
    role: str | None = None


class CaseStudyResponse(BaseModel):
    id: str
    project_name: str
    description: str
    skills: list[str]
    domain: str
    outcomes: str
    role: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


AnalyzeArtifact = Literal["cover_letter", "proposal", "questions", "resume_points"]

ALL_ANALYZE_ARTIFACTS: tuple[AnalyzeArtifact, ...] = (
    "cover_letter",
    "proposal",
    "questions",
    "resume_points",
)


class AnalyzeJobRequest(BaseModel):
    job_title: str = Field(min_length=1)
    job_description: str = Field(min_length=1)
    platform: Literal["linkedin", "upwork"]
    artifacts: list[AnalyzeArtifact] | None = Field(
        default=None,
        description="When set, generate only these outputs. Omit to generate the full package.",
    )


class MatchedProject(BaseModel):
    project_name: str
    relevance_score: float
    domain: str = ""
    role: str = ""


class AnalyzeJobResponse(BaseModel):
    cover_letter: str | None = None
    proposal: str | None = None
    questions: list[str] | None = None
    resume_points: list[str] | None = None
    matched_projects: list[MatchedProject] = Field(default_factory=list)
    generated: list[AnalyzeArtifact] = Field(default_factory=list)


class LLMAnalyzeOutput(BaseModel):
    cover_letter: str | None = None
    proposal: str | None = None
    questions: list[str] | None = None
    resume_points: list[str] | None = None


class RetrieveRequest(BaseModel):
    job_title: str = Field(default="", max_length=500)
    job_description: str = Field(min_length=1)
    top_k: int | None = Field(default=None, ge=1, le=20)


class RetrieveMatch(BaseModel):
    case_study_id: str = ""
    project_name: str
    relevance_score: float
    domain: str = ""
    skills: list[str] = Field(default_factory=list)
    description_excerpt: str = ""
    outcomes_excerpt: str = ""


class RetrieveResponse(BaseModel):
    matches: list[RetrieveMatch] = Field(default_factory=list)


class CandidateCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    headline: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    website: str = ""
    skills: list[str] = Field(default_factory=list)
    summary: str = ""


class CandidateUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    headline: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    website: str | None = None
    skills: list[str] | None = None
    summary: str | None = None


class CandidateResponse(BaseModel):
    id: str
    full_name: str
    headline: str
    email: str
    phone: str
    location: str
    website: str
    skills: list[str]
    summary: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GenerateResumeRequest(BaseModel):
    job_title: str = Field(min_length=1)
    job_description: str = Field(min_length=1)
    platform: Literal["linkedin", "upwork"] = "linkedin"
    top_k: int | None = Field(default=None, ge=1, le=20)
    candidate_id: str | None = None
    candidate_name: str = ""
    candidate_headline: str = ""
    candidate_skills: list[str] = Field(default_factory=list)
    candidate_summary: str = ""


class GenerateResumeResponse(BaseModel):
    resume_markdown: str
    matched_projects: list[MatchedProject] = Field(default_factory=list)


class LLMResumeOutput(BaseModel):
    resume_markdown: str


class CaseStudyBulkCreate(BaseModel):
    items: list[CaseStudyCreate] = Field(min_length=1, max_length=50)


class CaseStudyBulkResult(BaseModel):
    created: list[CaseStudyResponse] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class AssistantChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class AssistantChatRequest(BaseModel):
    messages: list[AssistantChatMessage] = Field(min_length=1, max_length=50)
    job_title: str = ""
    job_description: str = ""
    platform: Literal["linkedin", "upwork", ""] = ""
    use_rag: bool = True


class AssistantChatResponse(BaseModel):
    reply: str
    matched_projects: list[MatchedProject] = Field(default_factory=list)
