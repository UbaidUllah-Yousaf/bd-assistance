#!/usr/bin/env python3
"""BD Assistant Cursor hook dispatcher. Reads stdin JSON; logs to workflows.json log_file."""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOKS_DIR = Path(__file__).resolve().parent
WORKFLOWS_PATH = HOOKS_DIR / "workflows.json"

CASE_STUDY_PATHS = (
    "case_study_service.py",
    "case_studies.py",
    "1_Knowledge_Base.py",
    "sample_case_studies.json",
    "app/scripts/seed.py",
)
RETRIEVE_PATHS = ("rag.py", "retrieve.py", "2_Proposal_Studio.py")
GENERATION_PATHS = ("llm.py", "analyze_job.py", "generate_resume.py")
EXTENSION_PATHS = ("background.js", "content/sidebar.js", "content/job-page.js")
PROMPT_PATHS = ("app/prompts/analyze_job.py", "app/prompts/generate_resume.py")

AI_SDK_PATTERN = re.compile(
    r"google\.genai|@google/genai|openai|anthropic|pinecone",
    re.IGNORECASE,
)
RAG_REQUIRED_PATTERN = re.compile(
    r"embed_and_query|build_context_block|retrieve_relevant",
)
GENERATE_CONTENT_PATTERN = re.compile(r"generate_content|models\.generate")
GENERATION_PROMPT_PATTERN = re.compile(
    r"\b(generate|write|draft).{0,40}\b(proposal|cover\s*letter|resume)\b",
    re.IGNORECASE,
)
RETRIEVAL_PROMPT_PATTERN = re.compile(
    r"\b(retrieve|rag\.|/retrieve|embed_and_query|validate_rag)\b",
    re.IGNORECASE,
)


def _load_manifest() -> dict:
    with WORKFLOWS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def _log(workflow: str, event: str, status: str, message: str, **extra: object) -> None:
    manifest = _load_manifest()
    log_path = ROOT / manifest["log_file"]
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "workflow": workflow,
        "hook_event": event,
        "status": status,
        "message": message,
        **extra,
    }
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        print(line, file=sys.stderr, end="")


def _combined_edit_text(payload: dict) -> str:
    parts: list[str] = []
    for edit in payload.get("edits") or []:
        parts.append(edit.get("old_string") or "")
        parts.append(edit.get("new_string") or "")
    return "\n".join(parts)


def _tool_write_text(payload: dict) -> str:
    tool_input = payload.get("tool_input") or {}
    content = tool_input.get("contents") or tool_input.get("content") or ""
    for item in tool_input.get("files") or []:
        content += "\n" + (item.get("content") or "")
    return content


def _path_matches(file_path: str, fragments: tuple[str, ...]) -> bool:
    return any(fragment in file_path for fragment in fragments)


def _detect_from_file_edit(payload: dict) -> str | None:
    file_path = payload.get("file_path") or ""
    text = _combined_edit_text(payload)

    if _path_matches(file_path, EXTENSION_PATHS):
        if "job-page.js" in file_path or "detectPlatform" in text or "getJobKey" in text:
            return "job_page_detected"
        if "analyzeJob" in text or "analyze-job" in text:
            return "generate_from_extension"
        if AI_SDK_PATTERN.search(text):
            return "generate_from_extension"

    if _path_matches(file_path, CASE_STUDY_PATHS):
        if re.search(r"delete_case_study|delete_vector", text):
            return "project_deleted"
        if re.search(r"update_case_study|CaseStudyUpdate", text):
            return "project_updated"
        if re.search(
            r"create_case_study|CaseStudyCreate|bulk_create|Save case study",
            text,
            re.IGNORECASE,
        ):
            return "project_created"

    if _path_matches(file_path, RETRIEVE_PATHS):
        if "embed_and_query" in text or "/retrieve" in text:
            return "projects_retrieved"

    if _path_matches(file_path, GENERATION_PATHS):
        if "generate_resume" in text or "generate-resume" in file_path:
            return "generate_resume"
        if "analyze_job" in text or "analyze-job" in file_path:
            return "job_submitted"
        if "proposal" in text.lower() and "cover_letter" in text:
            return "job_submitted"

    if _path_matches(file_path, PROMPT_PATHS):
        if "generate_resume" in file_path:
            return "generate_resume"
        return "generate_proposal"

    return None


def _detect_from_shell(payload: dict, phase: str) -> str | None:
    cmd = ""
    if phase == "before":
        cmd = payload.get("command") or ""
    else:
        tool_input = payload.get("tool_input") or {}
        cmd = tool_input.get("command") or ""
    cmd_lower = cmd.lower()

    if re.search(r"/case-studies\b", cmd) and re.search(r"\bpost\b", cmd_lower):
        return "project_created"
    if re.search(r"/case-studies/", cmd) and re.search(r"\bput\b", cmd_lower):
        return "project_updated"
    if re.search(r"/case-studies/", cmd) and re.search(r"\bdelete\b", cmd_lower):
        return "project_deleted"
    if "/analyze-job" in cmd:
        return "job_submitted" if phase == "before" else "generate_from_extension"
    if "/retrieve" in cmd:
        return "projects_retrieved"
    if "/generate-resume" in cmd:
        return "generate_resume"
    if "uvicorn" in cmd_lower or "streamlit" in cmd_lower:
        return None
    return None


def _detect_from_prompt(payload: dict) -> str | None:
    prompt = payload.get("prompt") or ""
    if not GENERATION_PROMPT_PATTERN.search(prompt):
        return None
    if "resume" in prompt.lower():
        return "generate_resume"
    if "cover" in prompt.lower():
        return "generate_cover_letter"
    return "generate_proposal"


def _detect_from_pre_tool_use(payload: dict) -> str | None:
    tool_name = payload.get("tool_name") or ""
    if tool_name != "Write":
        return None
    tool_input = payload.get("tool_input") or {}
    file_path = tool_input.get("path") or tool_input.get("file_path") or ""
    content = tool_input.get("contents") or tool_input.get("content") or ""
    if not file_path and isinstance(tool_input.get("files"), list):
        for f in tool_input["files"]:
            file_path = f.get("path") or file_path
            content += f.get("content") or ""

    if _path_matches(file_path, EXTENSION_PATHS) and AI_SDK_PATTERN.search(content):
        return "generate_from_extension"

    if "llm.py" in file_path:
        if GENERATE_CONTENT_PATTERN.search(content) and not RAG_REQUIRED_PATTERN.search(
            content
        ):
            return "generate_proposal"
    return None


def detect_workflow(payload: dict, event: str) -> str | None:
    if event == "afterFileEdit":
        return _detect_from_file_edit(payload)
    if event in ("beforeShellExecution", "afterShellExecution"):
        phase = "before" if event == "beforeShellExecution" else "after"
        return _detect_from_shell(payload, phase)
    if event == "postToolUse":
        return _detect_from_shell(payload, "after")
    if event == "beforeSubmitPrompt":
        return _detect_from_prompt(payload)
    if event == "preToolUse":
        return _detect_from_pre_tool_use(payload)
    return None


def _handle_project_created(payload: dict, event: str) -> dict:
    _log(
        "project_created",
        event,
        "ok",
        "Case study create path touched; ensure Pinecone sync via Gemini embeddings",
        component="FastAPI|Pinecone|Streamlit",
    )
    return {}


def _handle_project_updated(payload: dict, event: str) -> dict:
    _log(
        "project_updated",
        event,
        "ok",
        "Case study update; _sync_to_pinecone should re-embed",
        component="FastAPI|Pinecone",
    )
    return {}


def _handle_project_deleted(payload: dict, event: str) -> dict:
    text = _combined_edit_text(payload)
    if "delete_vector" not in text and event == "afterFileEdit":
        _log(
            "project_deleted",
            event,
            "warn",
            "Delete path edited but pinecone delete_vector not seen in diff",
            component="Pinecone",
        )
    else:
        _log("project_deleted", event, "ok", "Case study delete path", component="Pinecone")
    return {}


def _handle_job_submitted(payload: dict, event: str) -> dict:
    _log(
        "job_submitted",
        event,
        "ok",
        "Job analyze path; backend must rag.embed_and_query before Gemini",
        component="FastAPI|Gemini|Pinecone",
    )
    return {}


def _handle_projects_retrieved(payload: dict, event: str) -> dict:
    _log(
        "projects_retrieved",
        event,
        "ok",
        "RAG retrieval; run validate_rag_context before generation",
        component="FastAPI|Pinecone|Gemini",
    )
    out: dict = {}
    if event == "postToolUse":
        out["additional_context"] = (
            "BD hook: projects_retrieved — if generating proposal/cover letter/resume next, "
            "use only matched case studies (validate_rag_context). Streamlit/extension "
            "must call POST /retrieve or /analyze-job, not local AI."
        )
    return out


def _rag_bypass_denial(workflow: str) -> dict:
    _log(
        workflow,
        "preToolUse",
        "deny",
        "Blocked LLM change without RAG retrieval",
        component="FastAPI|Gemini",
    )
    return {
        "permission": "deny",
        "user_message": (
            "BD Assistant: AI generation must call rag.embed_and_query (or POST /retrieve) "
            "before Gemini generate_content. See .cursor/rules/case-study-grounding.mdc."
        ),
        "agent_message": (
            "Restore retrieval in llm.py: matches = rag.embed_and_query(...); "
            "build_context_block(matches); abort when matches is empty. "
            "Prompts stay in app/prompts/."
        ),
    }


def _handle_generation_prompt(payload: dict, workflow: str, event: str) -> dict:
    prompt = payload.get("prompt") or ""
    if not RETRIEVAL_PROMPT_PATTERN.search(prompt):
        _log(
            workflow,
            event,
            "warn",
            "User prompt requests generation without mentioning retrieval/RAG",
            component="FastAPI|Gemini",
        )
        return {
            "continue": True,
            "user_message": "",
        }
    _log(workflow, event, "ok", "Generation prompt mentions retrieval", component="FastAPI")
    return {"continue": True}


def _handle_generate_from_extension(payload: dict, event: str) -> dict:
    text = (
        _tool_write_text(payload)
        if event == "preToolUse"
        else _combined_edit_text(payload)
    )
    if AI_SDK_PATTERN.search(text):
        _log(
            "generate_from_extension",
            event,
            "deny",
            "AI SDK must not live in Chrome extension",
            component="Chrome Extension",
        )
        return {
            "permission": "deny",
            "user_message": "Chrome extension must not contain AI logic. Use background.js → POST /analyze-job only.",
            "agent_message": "Remove LLM/embedding imports from extension; backend owns Gemini + Pinecone.",
        }
    _log(
        "generate_from_extension",
        event,
        "ok",
        "Extension→API generation path",
        component="Chrome Extension|FastAPI",
    )
    return {}


def _handle_job_page_detected(payload: dict, event: str) -> dict:
    text = (
        _tool_write_text(payload)
        if event == "preToolUse"
        else _combined_edit_text(payload)
    )
    if AI_SDK_PATTERN.search(text):
        _log(
            "job_page_detected",
            event,
            "deny",
            "AI logic in job page script",
            component="Chrome Extension",
        )
        return {
            "permission": "deny",
            "user_message": "job-page.js must stay read-only extraction; no AI SDKs.",
            "agent_message": "Keep detection in content/job-page.js; generation via FastAPI only.",
        }
    _log(
        "job_page_detected",
        event,
        "ok",
        "Job page detection utilities updated",
        component="Chrome Extension",
    )
    return {}


HANDLERS = {
    "project_created": _handle_project_created,
    "project_updated": _handle_project_updated,
    "project_deleted": _handle_project_deleted,
    "job_submitted": _handle_job_submitted,
    "projects_retrieved": _handle_projects_retrieved,
    "generate_proposal": lambda p, e: _handle_generation_prompt(p, "generate_proposal", e),
    "generate_cover_letter": lambda p, e: _handle_generation_prompt(
        p, "generate_cover_letter", e
    ),
    "generate_resume": lambda p, e: _handle_generation_prompt(p, "generate_resume", e),
    "job_page_detected": _handle_job_page_detected,
    "generate_from_extension": _handle_generate_from_extension,
}


def _session_start_output() -> dict:
    _log("sessionStart", "sessionStart", "ok", "BD Assistant session initialized", component="all")
    return {
        "additional_context": (
            "CF BD Assistant hooks active. Architecture: Extension + Streamlit = HTTP only; "
            "FastAPI + Gemini + Pinecone = AI/RAG. All generation hooks require retrieve_projects "
            "before generate_content. Skills: .cursor/skills/retrieve_projects, validate_rag_context. "
            "Workflow spec: .cursor/hooks/workflows.json"
        )
    }


def main() -> None:
    raw = sys.stdin.read()
    payload: dict = {}
    if raw.strip():
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            _log("unknown", "parse_error", "error", raw[:500])
            print("{}")
            return

    event = payload.get("hook_event_name") or ""
    mode = (sys.argv[1] if len(sys.argv) > 1 else "auto").strip()

    if mode == "session_start_bd" or event == "sessionStart":
        print(json.dumps(_session_start_output()))
        return

    workflow = mode if mode != "auto" else detect_workflow(payload, event)
    if not workflow:
        print("{}")
        return

    handler = HANDLERS.get(workflow)
    if not handler:
        print("{}")
        return

    try:
        if workflow in ("generate_from_extension", "job_page_detected") and event == "preToolUse":
            result = HANDLERS[workflow](payload, event)
        elif workflow in ("generate_proposal", "generate_cover_letter", "generate_resume"):
            if event == "preToolUse":
                bypass = _detect_from_pre_tool_use(payload)
                if bypass:
                    result = _rag_bypass_denial(workflow)
                else:
                    result = {}
            elif event == "beforeSubmitPrompt":
                result = _handle_generation_prompt(payload, workflow, event)
            else:
                result = handler(payload, event)
        else:
            result = handler(payload, event)

        print(json.dumps(result))
    except Exception as exc:
        _log(workflow, event, "error", str(exc))
        print("{}")


if __name__ == "__main__":
    main()
