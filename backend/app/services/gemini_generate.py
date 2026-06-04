"""Gemini generate_content with retries, fallback models, and friendly errors."""

from __future__ import annotations

import ast
import time
from typing import Any

from google.genai import types
from google.genai.errors import APIError

from app.config import settings
from app.services.embeddings import get_client

RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}
RETRYABLE_STATUSES = {
    "UNAVAILABLE",
    "RESOURCE_EXHAUSTED",
    "INTERNAL",
    "DEADLINE_EXCEEDED",
    "ABORTED",
}


def model_candidates() -> list[str]:
    primary = settings.gemini_model.strip()
    fallbacks = [
        m.strip()
        for m in settings.gemini_fallback_models.split(",")
        if m.strip()
    ]
    ordered: list[str] = []
    seen: set[str] = set()
    for name in [primary, *fallbacks]:
        if name and name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered or ["gemini-2.0-flash"]


def is_retryable(exc: APIError) -> bool:
    if exc.code in RETRYABLE_HTTP_CODES:
        return True
    if exc.status in RETRYABLE_STATUSES:
        return True
    msg = (exc.message or str(exc)).lower()
    return "high demand" in msg or "unavailable" in msg or "overloaded" in msg


def _extract_api_message(exc: APIError) -> str:
    if exc.message:
        return str(exc.message)
    details = exc.details
    if isinstance(details, dict):
        err = details.get("error", details)
        if isinstance(err, dict) and err.get("message"):
            return str(err["message"])
    text = str(exc)
    if ". {" in text:
        try:
            payload = ast.literal_eval(text.split(". ", 1)[1])
            if isinstance(payload, dict):
                err = payload.get("error", payload)
                if isinstance(err, dict) and err.get("message"):
                    return str(err["message"])
        except (SyntaxError, ValueError):
            pass
    return text


def format_user_error(exc: Exception, models_tried: list[str]) -> str:
    if isinstance(exc, APIError):
        api_msg = _extract_api_message(exc)
        if exc.code == 503 or exc.status == "UNAVAILABLE":
            models_line = ", ".join(models_tried) if models_tried else settings.gemini_model
            return (
                "Gemini is temporarily overloaded (high demand). "
                f"Tried: {models_line}. "
                "Wait a minute and retry, or set GEMINI_MODEL=gemini-2.0-flash in "
                "backend/.env and restart the API. "
                f"Details: {api_msg}"
            )
        if exc.code == 429:
            return (
                "Gemini rate limit reached. Wait a moment and try again. "
                f"Details: {api_msg}"
            )
        return f"Gemini API error ({exc.code} {exc.status}): {api_msg}"

    return f"Gemini request failed: {exc}"


def generate_content(
    *,
    contents: str,
    temperature: float = 0.4,
    response_mime_type: str | None = None,
) -> Any:
    client = get_client()
    models_tried: list[str] = []
    last_exc: Exception | None = None
    max_retries = max(1, settings.gemini_max_retries)
    base_delay = max(0.5, settings.gemini_retry_delay_seconds)

    config_kwargs: dict[str, Any] = {"temperature": temperature}
    if response_mime_type:
        config_kwargs["response_mime_type"] = response_mime_type
    config = types.GenerateContentConfig(**config_kwargs)

    for model in model_candidates():
        models_tried.append(model)
        for attempt in range(max_retries):
            try:
                return client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=config,
                )
            except APIError as exc:
                last_exc = exc
                if is_retryable(exc) and attempt < max_retries - 1:
                    time.sleep(base_delay * (2**attempt))
                    continue
                if is_retryable(exc):
                    break
                raise RuntimeError(format_user_error(exc, models_tried)) from exc
            except Exception as exc:
                last_exc = exc
                raise RuntimeError(format_user_error(exc, models_tried)) from exc

    raise RuntimeError(format_user_error(last_exc or RuntimeError("Unknown error"), models_tried))
