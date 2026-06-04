"""Shared resume types (contact info for previews)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ResumeContact:
    email: str = ""
    phone: str = ""
    location: str = ""
    website: str = ""
