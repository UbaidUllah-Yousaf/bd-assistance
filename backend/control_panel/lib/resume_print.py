"""Browser print / Save-as-PDF for resumes (no server-side PDF)."""

from __future__ import annotations

import html

import streamlit.components.v1 as components


def build_print_document(resume_html: str, document_title: str = "Resume") -> str:
    """Wrap resume HTML in a printable page with window.print()."""
    safe_title = html.escape(document_title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
      background: #e2e8f0;
      color: #0f172a;
    }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      padding: 12px 16px;
      background: #0f172a;
      color: #f8fafc;
      position: sticky;
      top: 0;
      z-index: 100;
    }}
    .toolbar h1 {{
      font-size: 14px;
      font-weight: 600;
      margin: 0;
      flex: 1;
      min-width: 120px;
    }}
    .toolbar button {{
      padding: 10px 18px;
      font-size: 14px;
      font-weight: 600;
      border: none;
      border-radius: 8px;
      cursor: pointer;
      background: #2563eb;
      color: #fff;
    }}
    .toolbar button:hover {{ background: #1d4ed8; }}
    .toolbar .hint {{
      font-size: 12px;
      color: #94a3b8;
      width: 100%;
    }}
    .canvas {{
      padding: 20px;
      display: flex;
      justify-content: center;
    }}
    @media (max-width: 640px) {{
      .canvas {{ padding: 10px; }}
    }}
    @media print {{
      body {{ background: #fff; }}
      .no-print {{ display: none !important; }}
      .canvas {{
        padding: 0;
        display: block;
      }}
      .resume-preview-wrap,
      .resume-preview {{
        border: none !important;
        box-shadow: none !important;
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
      }}
      @page {{
        size: letter;
        margin: 0.55in;
      }}
    }}
  </style>
</head>
<body>
  <div class="toolbar no-print">
    <h1>{safe_title}</h1>
    <button type="button" onclick="printResume()">Print / Save as PDF</button>
    <p class="hint">In the print dialog, choose &quot;Save as PDF&quot; (or your system PDF printer) to download.</p>
  </div>
  <div class="canvas" id="resume-print-root">
    {resume_html}
  </div>
  <script>
    function printResume() {{
      window.print();
    }}
  </script>
</body>
</html>"""


def render_print_resume(
    resume_html: str,
    document_title: str = "Resume",
    *,
    height: int = 780,
    scrolling: bool = True,
) -> None:
    """Render printable resume in an iframe; user prints via the browser (window.print)."""
    components.html(build_print_document(resume_html, document_title), height=height, scrolling=scrolling)
