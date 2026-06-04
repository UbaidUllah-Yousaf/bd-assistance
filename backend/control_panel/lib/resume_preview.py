"""HTML preview for ATS-standard resumes with distinct per-template styling."""

from __future__ import annotations

import html
import re

from lib.resume_templates import ResumeTemplate

_ATS_FONT = "Calibri, Arial, Helvetica, sans-serif"
_SERIF_FONT = "Georgia, 'Times New Roman', Times, serif"

_PRINT_CSS = """
@media print {
  .resume-preview-wrap { width: 100%; overflow: visible; margin: 0; }
  .resume-preview {
    border: none !important;
    border-radius: 0 !important;
    padding: 0 !important;
    font-size: 11pt;
    box-shadow: none !important;
  }
  .section-title, .subsection-title { page-break-after: avoid; }
  .body-list { page-break-inside: avoid; }
}
@media (max-width: 640px) {
  .resume-preview { padding: 14px 16px !important; }
  .header-executive .header-row { flex-direction: column !important; align-items: flex-start !important; }
  .header-classic { text-align: left !important; }
}
"""


def _inline_md(text: str) -> str:
    escaped = html.escape(text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)


def _parse_blocks(markdown: str) -> list[dict]:
    blocks: list[dict] = []
    current_section: dict | None = None

    for line in markdown.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("## "):
            current_section = {"heading": stripped[3:].strip(), "level": 2, "items": []}
            blocks.append(current_section)
        elif stripped.startswith("### "):
            current_section = {"heading": stripped[4:].strip(), "level": 3, "items": []}
            blocks.append(current_section)
        elif stripped.startswith("# "):
            blocks.append({"heading": stripped[2:].strip(), "level": 1, "items": []})
            current_section = None
        elif stripped.startswith("- ") or stripped.startswith("* "):
            item = stripped[2:].strip()
            if current_section is not None:
                current_section["items"].append(item)
            else:
                blocks.append({"heading": "", "level": 0, "items": [item]})
        else:
            if current_section is not None:
                current_section["items"].append(stripped)
            else:
                blocks.append({"heading": "", "level": 0, "items": [stripped]})

    return blocks


def _contact_line(contact: dict, separator: str = " · ") -> str:
    parts = [
        contact.get("email", ""),
        contact.get("phone", ""),
        contact.get("location", ""),
        contact.get("website", ""),
    ]
    return separator.join(p for p in parts if p)


def _is_skills_section(heading: str) -> bool:
    return heading.lower().strip() in {
        "technical skills",
        "skills",
        "core skills",
        "key skills",
    }


def _skills_plain_html(items: list[str], *, boxed: bool = False) -> str:
    flat: list[str] = []
    for item in items:
        for part in re.split(r"[,;·|]", item):
            s = part.strip().lstrip("-* ").strip()
            if s:
                flat.append(s)
    if not flat:
        return ""
    text = ", ".join(html.escape(s) for s in flat)
    cls = "skills-plain skills-boxed" if boxed else "skills-plain"
    return f'<p class="{cls}">{text}</p>'


def render_html_preview(
    markdown: str,
    template: ResumeTemplate,
    primary_color: str,
    accent_color: str,
    candidate_name: str,
    headline: str = "",
    contact: dict | None = None,
    skills: list[str] | None = None,
) -> str:
    del skills
    contact = contact or {}
    blocks = _parse_blocks(markdown)
    layout = template.layout
    contact_line = _contact_line(contact)
    if layout == "compact":
        contact_line = _contact_line(contact, " | ")

    css = _css_for_layout(layout, primary_color, accent_color)
    header = _html_header(
        layout, candidate_name, headline, contact_line, primary_color, accent_color
    )
    skills_boxed = layout in {"indigo", "burgundy"}

    body_parts: list[str] = []
    for block in blocks:
        heading = block.get("heading", "")
        level = block.get("level", 2)
        items = block.get("items", [])

        if heading and level == 2:
            body_parts.append(
                f'<h2 class="section-title"><span>{html.escape(heading)}</span></h2>'
            )
            if _is_skills_section(heading) and items:
                body_parts.append(_skills_plain_html(items, boxed=skills_boxed))
                continue
        elif heading and level == 3:
            body_parts.append(f'<h3 class="subsection-title">{html.escape(heading)}</h3>')
        elif heading and level == 1:
            continue

        if items:
            if _is_skills_section(heading):
                body_parts.append(_skills_plain_html(items, boxed=skills_boxed))
            elif len(items) > 1 or heading:
                lis = "".join(f"<li>{_inline_md(item)}</li>" for item in items)
                body_parts.append(f'<ul class="body-list">{lis}</ul>')
            else:
                body_parts.append(f'<p class="body-text">{_inline_md(items[0])}</p>')

    body_html = "\n".join(body_parts)

    return f"""
    <div class="resume-preview-wrap">
      <div class="resume-preview resume-{layout}">
        <style>{css}</style>
        {header}
        <div class="resume-body">{body_html}</div>
      </div>
    </div>
    """


def _html_header(
    layout: str,
    name: str,
    headline: str,
    contact_line: str,
    primary: str,
    accent: str,
) -> str:
    safe_name = html.escape(name or "Your Name")
    safe_headline = html.escape(headline)
    safe_contact = html.escape(contact_line)
    headline_html = f'<p class="header-headline">{safe_headline}</p>' if safe_headline else ""
    contact_html = f'<p class="header-contact">{safe_contact}</p>' if safe_contact else ""

    if layout == "classic":
        return f"""
        <div class="header-classic">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
          <div class="header-ornament"><span></span></div>
        </div>"""

    if layout == "executive":
        return f"""
        <div class="header-executive">
          <div class="header-row">
            <div class="header-main">
              <h1 class="header-name">{safe_name}</h1>
              {headline_html}
            </div>
            <div class="header-side">{contact_html}</div>
          </div>
        </div>"""

    if layout == "modern":
        return f"""
        <div class="header-modern">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
        </div>"""

    if layout == "indigo":
        return f"""
        <div class="header-indigo">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
        </div>"""

    if layout == "traditional":
        return f"""
        <div class="header-traditional">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
          <hr class="header-rule" />
        </div>"""

    if layout == "minimal":
        return f"""
        <div class="header-minimal">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
        </div>"""

    if layout == "forest":
        return f"""
        <div class="header-forest">
          <div class="header-accent-line"></div>
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
        </div>"""

    if layout == "burgundy":
        return f"""
        <div class="header-burgundy">
          <h1 class="header-name">{safe_name}</h1>
          {headline_html}
          {contact_html}
        </div>"""

    if layout == "compact":
        meta_parts = [p for p in (safe_headline, safe_contact) if p]
        meta_html = (
            f'<p class="header-meta">{" — ".join(meta_parts)}</p>' if meta_parts else ""
        )
        return f"""
        <div class="header-compact">
          <h1 class="header-name">{safe_name}</h1>
          {meta_html}
        </div>"""

    # ats_standard (default)
    return f"""
    <div class="header-standard">
      <h1 class="header-name">{safe_name}</h1>
      {headline_html}
      {contact_html}
    </div>"""


def _css_for_layout(layout: str, primary: str, accent: str) -> str:
    builders = {
        "ats_standard": _css_standard,
        "traditional": _css_traditional,
        "compact": _css_compact,
        "classic": _css_classic,
        "modern": _css_modern,
        "executive": _css_executive,
        "minimal": _css_minimal,
        "indigo": _css_indigo,
        "forest": _css_forest,
        "burgundy": _css_burgundy,
    }
    builder = builders.get(layout, _css_standard)
    return builder(primary, accent) + _PRINT_CSS


def _css_base_shell(primary: str, accent: str, font: str, body_size: str, extra: str = "") -> str:
    return f"""
    .resume-preview {{
      font-family: {font};
      font-size: {body_size};
      line-height: 1.5;
      color: #1f2937;
      background: #fff;
      padding: 28px 32px;
      border: 1px solid #e5e7eb;
      border-radius: 4px;
      max-width: 100%;
      width: 100%;
      box-sizing: border-box;
      word-wrap: break-word;
    }}
    .header-name {{ margin: 0 0 4px; font-weight: 700; line-height: 1.15; }}
    .header-headline {{ margin: 0 0 6px; }}
    .header-contact {{ margin: 0 0 16px; }}
    .subsection-title {{ margin: 10px 0 6px; font-weight: 700; }}
    .skills-plain {{ margin: 0 0 14px; }}
    .skills-boxed {{
      padding: 10px 12px;
      border-radius: 6px;
      background: {accent}12;
      border: 1px solid {accent}33;
    }}
    .body-text {{ margin: 0 0 10px; }}
    .body-list {{ margin: 0 0 14px 20px; padding: 0; }}
    .body-list li {{ margin-bottom: 5px; }}
    {extra}
    """


def _css_standard(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "14px") + f"""
    .resume-ats_standard .header-standard {{
      border-bottom: 3px double {primary};
      padding-bottom: 14px;
      margin-bottom: 8px;
    }}
    .resume-ats_standard .header-name {{
      font-size: 26px;
      color: {primary};
      letter-spacing: -0.02em;
    }}
    .resume-ats_standard .header-headline {{ color: {accent}; font-size: 15px; font-weight: 600; }}
    .resume-ats_standard .header-contact {{ font-size: 12px; color: #4b5563; margin-bottom: 0; }}
    .resume-ats_standard .section-title {{
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.12em;
      color: {primary};
      border-bottom: 2px solid {primary};
      padding-bottom: 5px;
      margin: 22px 0 12px;
    }}
    .resume-ats_standard .section-title span {{ display: block; }}
    .resume-ats_standard .subsection-title {{ color: {primary}; font-size: 14px; }}
    """


def _css_traditional(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _SERIF_FONT, "14px") + f"""
    .resume-traditional .header-traditional {{ text-align: center; padding-bottom: 4px; }}
    .resume-traditional .header-name {{
      font-size: 28px;
      color: {primary};
      font-variant: small-caps;
      letter-spacing: 0.04em;
    }}
    .resume-traditional .header-headline {{ font-style: italic; color: #444; text-align: center; }}
    .resume-traditional .header-contact {{ text-align: center; font-size: 12px; color: #555; margin-bottom: 8px; }}
    .resume-traditional .header-rule {{ border: none; border-top: 1px solid {accent}; margin: 0 0 18px; }}
    .resume-traditional .section-title {{
      text-align: center;
      font-size: 13px;
      font-weight: 700;
      color: {primary};
      margin: 24px 0 12px;
      border: none;
    }}
    .resume-traditional .section-title span {{
      display: inline-block;
      padding: 0 16px;
      border-bottom: 1px solid {accent};
    }}
    .resume-traditional .resume-body {{ padding: 0 12px; }}
    .resume-traditional .body-list {{ margin-left: 28px; }}
    .resume-traditional .subsection-title {{ font-style: italic; color: {primary}; }}
    """


def _css_compact(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "12.5px") + f"""
    .resume-compact {{
      padding: 18px 22px !important;
      line-height: 1.35 !important;
    }}
    .resume-compact .header-compact {{ margin-bottom: 6px; }}
    .resume-compact .header-name {{ font-size: 20px; color: {primary}; }}
    .resume-compact .header-meta {{
      font-size: 11px;
      color: #475569;
      margin: 0 0 10px;
      line-height: 1.4;
    }}
    .resume-compact .section-title {{
      font-size: 10px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: {primary};
      margin: 12px 0 6px;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 2px;
    }}
    .resume-compact .subsection-title {{ font-size: 12.5px; margin: 8px 0 4px; }}
    .resume-compact .body-list {{ margin-bottom: 8px; }}
    .resume-compact .body-list li {{ margin-bottom: 2px; }}
    """


def _css_classic(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _SERIF_FONT, "14px") + f"""
    .resume-classic .header-classic {{ text-align: center; margin-bottom: 6px; }}
    .resume-classic .header-name {{
      font-size: 30px;
      color: {primary};
      font-family: Georgia, 'Times New Roman', serif;
    }}
    .resume-classic .header-headline {{ color: #374151; text-align: center; font-size: 16px; }}
    .resume-classic .header-contact {{ text-align: center; font-size: 12px; color: #6b7280; margin-bottom: 12px; }}
    .resume-classic .header-ornament {{
      display: flex;
      justify-content: center;
      margin-bottom: 18px;
    }}
    .resume-classic .header-ornament span {{
      display: block;
      width: 120px;
      height: 3px;
      background: linear-gradient(90deg, transparent, {accent}, transparent);
    }}
    .resume-classic .section-title {{
      text-align: center;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: {primary};
      margin: 20px 0 12px;
    }}
    .resume-classic .section-title span {{
      display: inline-block;
      padding-bottom: 6px;
      border-bottom: 2px solid {accent};
    }}
    .resume-classic .subsection-title {{
      text-align: left;
      color: {primary};
      border-left: 3px solid {accent};
      padding-left: 10px;
    }}
    """


def _css_modern(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "14px") + f"""
    .resume-modern {{
      border-left: 6px solid {accent} !important;
      padding-left: 26px !important;
    }}
    .resume-modern .header-modern {{
      padding-bottom: 12px;
      margin-bottom: 4px;
      border-bottom: 1px solid #e5e7eb;
    }}
    .resume-modern .header-name {{ font-size: 28px; color: {primary}; }}
    .resume-modern .header-headline {{ color: {accent}; font-size: 16px; font-weight: 600; }}
    .resume-modern .header-contact {{ font-size: 12px; color: #64748b; margin-bottom: 0; }}
    .resume-modern .section-title {{
      font-size: 15px;
      font-weight: 700;
      color: {primary};
      margin: 20px 0 10px;
      border: none;
      padding-left: 14px;
      border-left: 5px solid {accent};
    }}
    .resume-modern .subsection-title {{ color: {primary}; }}
    .resume-modern .body-list li::marker {{ color: {accent}; }}
    """


def _css_executive(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "14px") + f"""
    .resume-executive .header-executive {{
      background: {primary}08;
      padding: 20px 18px;
      margin: -8px -8px 16px;
      border-radius: 4px;
      border-left: 5px solid {primary};
    }}
    .resume-executive .header-row {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 20px;
      flex-wrap: wrap;
    }}
    .resume-executive .header-name {{ font-size: 32px; color: {primary}; }}
    .resume-executive .header-headline {{ font-size: 15px; color: {accent}; font-weight: 600; }}
    .resume-executive .header-side .header-contact {{
      text-align: right;
      font-size: 11px;
      color: #475569;
      margin: 0;
      line-height: 1.6;
    }}
    .resume-executive .section-title {{
      margin: 20px 0 10px;
      background: {primary};
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      padding: 6px 12px;
    }}
    .resume-executive .section-title span {{ display: block; }}
    .resume-executive .subsection-title {{ font-size: 15px; color: {primary}; }}
    """


def _css_minimal(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "15px") + f"""
    .resume-minimal {{
      padding: 40px 36px !important;
      border: none !important;
      box-shadow: none !important;
    }}
    .resume-minimal .header-minimal {{ margin-bottom: 28px; }}
    .resume-minimal .header-name {{
      font-size: 22px;
      font-weight: 500;
      color: {primary};
      letter-spacing: 0.02em;
    }}
    .resume-minimal .header-headline {{ color: {accent}; font-weight: 400; font-size: 14px; }}
    .resume-minimal .header-contact {{ color: #9ca3af; font-size: 12px; margin-bottom: 0; }}
    .resume-minimal .section-title {{
      font-size: 13px;
      font-weight: 500;
      color: {accent};
      text-transform: none;
      letter-spacing: 0.02em;
      margin: 28px 0 12px;
      border: none;
    }}
    .resume-minimal .subsection-title {{ font-weight: 500; color: #374151; }}
    .resume-minimal .body-list {{ list-style: none; margin-left: 0; }}
    .resume-minimal .body-list li {{
      padding-left: 0;
      margin-bottom: 8px;
      color: #4b5563;
    }}
    """


def _css_indigo(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "14px") + f"""
    .resume-indigo {{
      border-top: 8px solid {primary} !important;
      padding-top: 22px !important;
    }}
    .resume-indigo .header-indigo .header-name {{ font-size: 27px; color: {primary}; }}
    .resume-indigo .header-headline {{ color: {accent}; font-weight: 600; }}
    .resume-indigo .header-contact {{ font-size: 12px; color: #6366f1; margin-bottom: 12px; }}
    .resume-indigo .section-title {{
      margin: 18px 0 10px;
      border: none;
      padding: 0;
    }}
    .resume-indigo .section-title span {{
      display: inline-block;
      background: {primary};
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      padding: 5px 14px;
      border-radius: 4px;
    }}
    .resume-indigo .subsection-title {{ color: {primary}; border-bottom: 1px dashed {accent}44; padding-bottom: 4px; }}
    .resume-indigo .skills-boxed {{ background: {accent}15; border-color: {accent}55; }}
    """


def _css_forest(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _ATS_FONT, "14px") + f"""
    .resume-forest .header-forest {{ position: relative; padding-left: 18px; margin-bottom: 8px; }}
    .resume-forest .header-accent-line {{
      position: absolute;
      left: 0;
      top: 4px;
      bottom: 4px;
      width: 5px;
      background: {accent};
      border-radius: 3px;
    }}
    .resume-forest .header-name {{ font-size: 26px; color: {primary}; }}
    .resume-forest .header-headline {{ color: {accent}; font-weight: 600; }}
    .resume-forest .header-contact {{ font-size: 12px; color: #166534; }}
    .resume-forest .section-title {{
      font-size: 13px;
      font-weight: 700;
      color: {primary};
      margin: 20px 0 10px;
      padding-bottom: 6px;
      border-bottom: 2px solid {accent};
    }}
    .resume-forest .body-list {{ list-style-type: disc; }}
    .resume-forest .body-list li::marker {{ color: {accent}; font-size: 1.1em; }}
    .resume-forest .subsection-title {{ color: {primary}; }}
    """


def _css_burgundy(primary: str, accent: str) -> str:
    return _css_base_shell(primary, accent, _SERIF_FONT, "14px") + f"""
    .resume-burgundy {{
      border: 2px solid {primary}22 !important;
    }}
    .resume-burgundy .header-burgundy {{
      text-align: center;
      padding-bottom: 14px;
      border-bottom: 1px solid {accent};
      margin-bottom: 10px;
    }}
    .resume-burgundy .header-name {{
      font-size: 28px;
      color: {primary};
      letter-spacing: 0.03em;
    }}
    .resume-burgundy .header-headline {{ color: {accent}; font-weight: 600; text-align: center; }}
    .resume-burgundy .header-contact {{ text-align: center; color: #7f1d1d; font-size: 12px; }}
    .resume-burgundy .section-title {{
      text-align: center;
      margin: 22px 0 12px;
      border: none;
    }}
    .resume-burgundy .section-title span {{
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.2em;
      color: {primary};
      padding: 0 8px;
      border-top: 1px solid {accent};
      border-bottom: 1px solid {accent};
      padding-top: 6px;
      padding-bottom: 6px;
    }}
    .resume-burgundy .subsection-title {{ color: {primary}; font-family: {_ATS_FONT}; }}
    .resume-burgundy .skills-boxed {{ background: {primary}0a; border-color: {accent}66; }}
    """
