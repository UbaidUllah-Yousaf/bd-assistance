"""Normalize LLM markdown and render via Streamlit."""

from __future__ import annotations

import re

import streamlit as st


def prepare_markdown(text: str) -> str:
    if not text:
        return ""
    normalized = text.replace("\r\n", "\n").strip()
    lines = normalized.split("\n")
    out: list[str] = []

    for i, line in enumerate(lines):
        stripped = line.strip()
        if i > 0 and stripped:
            prev = lines[i - 1].strip()
            if prev:
                if re.match(r"^#{1,6}\s", stripped):
                    out.append("")
                elif re.match(r"^[-*+]\s", stripped) and not re.match(
                    r"^[-*+]\s", prev
                ):
                    out.append("")
                elif re.match(r"^\d+\.\s", stripped) and not re.match(
                    r"^\d+\.\s", prev
                ):
                    out.append("")
        out.append(line)

    return "\n".join(out)


def display_markdown(text: str) -> None:
    st.markdown(prepare_markdown(text))
