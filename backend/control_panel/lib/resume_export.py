"""Plain-text resume export for ATS paste fields and legacy systems."""

from __future__ import annotations

import re


def _contact_line(contact: dict) -> str:
    parts = [
        contact.get("email", ""),
        contact.get("phone", ""),
        contact.get("location", ""),
        contact.get("website", ""),
    ]
    return " | ".join(p for p in parts if p)


def _strip_inline_md(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text.strip())


def markdown_to_ats_plain_text(
    markdown: str,
    *,
    candidate_name: str = "",
    headline: str = "",
    contact: dict | None = None,
) -> str:
    """Single-column plain text suitable for ATS paste boxes."""
    contact = contact or {}
    lines: list[str] = []

    if candidate_name.strip():
        lines.append(candidate_name.strip())
    if headline.strip():
        lines.append(headline.strip())
    contact_line = _contact_line(contact)
    if contact_line:
        lines.append(contact_line)
    if lines:
        lines.append("")

    for raw in markdown.splitlines():
        stripped = raw.strip()
        if not stripped:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        if stripped.startswith("# "):
            lines.append(stripped[2:].strip().upper())
            lines.append("")
        elif stripped.startswith("## "):
            lines.append(stripped[3:].strip().upper())
            lines.append("")
        elif stripped.startswith("### "):
            lines.append(_strip_inline_md(stripped[4:]))
        elif stripped.startswith(("- ", "* ")):
            lines.append(f"• {_strip_inline_md(stripped[2:])}")
        else:
            lines.append(_strip_inline_md(stripped))

    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"
