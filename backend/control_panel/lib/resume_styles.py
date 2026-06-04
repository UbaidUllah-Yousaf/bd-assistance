"""Shared responsive layout CSS for Streamlit resume pages."""

STREAMLIT_RESUME_PAGE_CSS = """
<style>
  /* Full-width resume preview in Streamlit main column */
  .resume-preview-wrap {
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    margin: 0.5rem 0 1rem;
  }
  .resume-preview-wrap .resume-preview {
    width: 100%;
    max-width: 100%;
    box-sizing: border-box;
  }
  @media (max-width: 900px) {
    [data-testid="column"] { min-width: 100% !important; flex: 1 1 100% !important; }
  }
  .skill-pill-row { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 4px; }
  .skill-pill {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
    background: var(--pill-bg, #eff6ff);
    color: var(--pill-fg, #1d4ed8);
    border: 1px solid var(--pill-border, #bfdbfe);
  }
</style>
"""


def inject_page_css() -> str:
    return STREAMLIT_RESUME_PAGE_CSS
