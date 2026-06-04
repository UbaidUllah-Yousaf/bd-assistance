from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.config import settings
from app.models.db import init_db
from app.routes import (
    analyze_job,
    assistant,
    candidates,
    case_studies,
    extension,
    generate_resume,
    retrieve,
)

app = FastAPI(title="BD Assistant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_job.router)
app.include_router(assistant.router)
app.include_router(retrieve.router)
app.include_router(generate_resume.router)
app.include_router(case_studies.router)
app.include_router(candidates.router)
app.include_router(extension.router)



@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    from app.config import settings

    from app.services.gemini_generate import model_candidates

    return {
        "status": "ok",
        "gemini_configured": bool(settings.gemini_api_key),
        "pinecone_configured": bool(settings.pinecone_api_key),
        "gemini_model": settings.gemini_model,
        "gemini_models_available": model_candidates(),
    }


@app.get("/admin")
def admin_redirect() -> RedirectResponse:
    """Legacy HTML admin — use Streamlit Admin page instead."""
    base = settings.streamlit_url.rstrip("/")
    return RedirectResponse(url=f"{base}/Admin", status_code=302)
