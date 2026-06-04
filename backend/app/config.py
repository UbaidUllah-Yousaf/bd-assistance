from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ENV_FILE = _BACKEND_DIR / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = ""
    pinecone_api_key: str = ""
    pinecone_index_name: str = "bd-case-studies"
    pinecone_namespace: str = "case-studies"
    database_url: str = "sqlite:///./bd_assistant.db"
    top_k: int = 5
    gemini_model: str = "gemini-2.5-flash"
    gemini_fallback_models: str = "gemini-2.0-flash,gemini-1.5-flash"
    gemini_max_retries: int = 3
    gemini_retry_delay_seconds: float = 2.0
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dimension: int = 768
    streamlit_url: str = "http://localhost:8501"
    extension_api_base_url: str = "http://localhost:8000"


settings = Settings()
