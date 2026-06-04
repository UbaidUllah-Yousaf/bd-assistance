"""ATS-standard resume templates — single column, plain skills, standard section headings."""

from __future__ import annotations

from dataclasses import dataclass

# Maps saved session template ids from older builds.
LEGACY_TEMPLATE_IDS: dict[str, str] = {
    "sidebar": "indigo",
    "ats_traditional": "traditional",
    "ats_compact": "compact",
}


@dataclass(frozen=True)
class ResumeTemplate:
    id: str
    name: str
    description: str
    default_primary: str
    default_accent: str
    font_heading: str
    layout: str


RESUME_TEMPLATES: tuple[ResumeTemplate, ...] = (
    ResumeTemplate(
        id="ats_standard",
        name="Standard",
        description="Double-rule header, bold uppercase section bars — clean corporate default.",
        default_primary="#111827",
        default_accent="#374151",
        font_heading="Helvetica-Bold",
        layout="ats_standard",
    ),
    ResumeTemplate(
        id="traditional",
        name="Traditional",
        description="Centered serif header, ornamental rules, italic job titles.",
        default_primary="#1a1a1a",
        default_accent="#4b5563",
        font_heading="Helvetica-Bold",
        layout="traditional",
    ),
    ResumeTemplate(
        id="compact",
        name="Compact",
        description="Dense one-page layout: single-line header meta, tight section spacing.",
        default_primary="#0f172a",
        default_accent="#475569",
        font_heading="Helvetica-Bold",
        layout="compact",
    ),
    ResumeTemplate(
        id="classic",
        name="Classic",
        description="Centered navy header with gradient rule; bordered section titles.",
        default_primary="#1e3a5f",
        default_accent="#2563eb",
        font_heading="Helvetica-Bold",
        layout="classic",
    ),
    ResumeTemplate(
        id="modern",
        name="Modern",
        description="Teal left stripe on page and sections; colored bullet markers.",
        default_primary="#0f766e",
        default_accent="#14b8a6",
        font_heading="Helvetica-Bold",
        layout="modern",
    ),
    ResumeTemplate(
        id="executive",
        name="Executive",
        description="Wide header band with contact on the right; inverted section labels.",
        default_primary="#1e293b",
        default_accent="#64748b",
        font_heading="Helvetica-Bold",
        layout="executive",
    ),
    ResumeTemplate(
        id="minimal",
        name="Minimal",
        description="Airy whitespace, light weights, borderless sections, dash-free bullet list.",
        default_primary="#374151",
        default_accent="#6b7280",
        font_heading="Helvetica-Bold",
        layout="minimal",
    ),
    ResumeTemplate(
        id="indigo",
        name="Indigo",
        description="Indigo top bar and pill-shaped section labels; boxed skills block.",
        default_primary="#4338ca",
        default_accent="#6366f1",
        font_heading="Helvetica-Bold",
        layout="indigo",
    ),
    ResumeTemplate(
        id="forest",
        name="Forest",
        description="Green vertical accent, underlined sections, highlighted list markers.",
        default_primary="#14532d",
        default_accent="#22c55e",
        font_heading="Helvetica-Bold",
        layout="forest",
    ),
    ResumeTemplate(
        id="burgundy",
        name="Burgundy",
        description="Formal centered header, double-rule section titles, burgundy framed border.",
        default_primary="#7f1d1d",
        default_accent="#dc2626",
        font_heading="Helvetica-Bold",
        layout="burgundy",
    ),
)

TEMPLATE_BY_ID = {t.id: t for t in RESUME_TEMPLATES}

COLOR_PRESETS: tuple[tuple[str, str, str], ...] = (
    ("Standard Black", "#111827", "#374151"),
    ("Navy & Blue", "#1e3a5f", "#2563eb"),
    ("Teal", "#0f766e", "#14b8a6"),
    ("Slate", "#1e293b", "#64748b"),
    ("Indigo", "#4338ca", "#6366f1"),
    ("Forest", "#14532d", "#22c55e"),
    ("Burgundy", "#7f1d1d", "#dc2626"),
    ("Charcoal", "#374151", "#9ca3af"),
)


def resolve_template_id(template_id: str) -> str:
    resolved = LEGACY_TEMPLATE_IDS.get(template_id, template_id)
    return resolved if resolved in TEMPLATE_BY_ID else default_template_id()


def get_template(template_id: str) -> ResumeTemplate:
    return TEMPLATE_BY_ID.get(resolve_template_id(template_id), RESUME_TEMPLATES[0])


def default_template_id() -> str:
    return RESUME_TEMPLATES[0].id
