# BD Assistant Backend

FastAPI backend with Pinecone RAG and Gemini 2.5 for business development content generation.

## Setup

Requires **Python 3.10+**.

```bash
cd backend
python3.12 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with GEMINI_API_KEY and PINECONE_API_KEY
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
./run_control_panel.sh   # Streamlit Admin + tools on :8501
```

The control panel calls the API at `API_BASE_URL` from `backend/.env` (default `http://localhost:8000`). On Railway, set `API_BASE_URL` on the **bd-control-panel** service to your public API URL.

## Seed Sample Data

```bash
python -m app.scripts.seed
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/analyze-job` | RAG + LLM job analysis |
| GET/POST | `/case-studies` | List / create case studies |
| GET/PUT/DELETE | `/case-studies/{id}` | Read / update / delete |
| GET | `/admin` | Redirects to Streamlit Admin (`STREAMLIT_URL`, default :8501/Admin) |

## Environment Variables

See `.env.example` for all configuration options.

## Railway

Config-as-code: `railway.api.toml` and `railway.streamlit.toml`. Full setup: [RAILWAY.md](RAILWAY.md).
