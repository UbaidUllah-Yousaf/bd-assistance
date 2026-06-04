# CF BD Assistant

AI-powered business development system for **LinkedIn** and **Upwork**: extract job requirements, retrieve company case studies (RAG), and generate cover letters, proposals, questions, and tailored resumes.

**Architecture:** Chrome extension and Streamlit control panel are UI-only; all intelligence runs in **`backend/`** (FastAPI + Gemini + Pinecone).

```
backend/
├── app/                 # FastAPI (RAG, LLM, case studies)
├── control_panel/       # Streamlit UI (calls API over HTTP)
├── requirements.txt     # Backend + Streamlit deps
└── run_control_panel.sh
```

---

## Quick Start

**Requires Python 3.10+.** (`google-genai` will not install on Python 3.8/3.9.)

```bash
cd backend
python3.12 -m venv venv
source venv/bin/activate
python --version   # must be 3.10+
pip install -r requirements.txt
cp .env.example .env
# Add GEMINI_API_KEY and PINECONE_API_KEY to .env
python -m app.scripts.seed
```

### 1. API server

```bash
uvicorn app.main:app --reload --port 8000
```

- Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Admin UI: Streamlit → **Admin** page ([http://localhost:8501/Admin](http://localhost:8501/Admin)); `/admin` redirects there

### 2. Streamlit control panel (same `backend/` venv)

In a second terminal, still from `backend/`:

```bash
source venv/bin/activate
./run_control_panel.sh
# or: streamlit run control_panel/Overview.py --server.port 8501
```

Open [http://localhost:8501](http://localhost:8501):

- **Knowledge Base** — add/import case studies (synced to Pinecone)
- **Proposal Studio** — retrieve projects and generate cover letters, proposals, and questions
- **Resume Builder** — all templates ATS-standard (Standard, Modern, Indigo, etc.), plain-text export, Print / Save as PDF

Uses `API_BASE_URL` from `backend/.env` (default `http://localhost:8000`).

**Admin login:** set `STREAMLIT_ADMIN_USERNAME` and `STREAMLIT_ADMIN_PASSWORD` in `backend/.env`. All control panel pages require sign-in.

### 3. Chrome extension

**Install (pick one):**

- **Streamlit** → sidebar **Chrome Extension** → download zip or **Load from this computer**
- **API** → [http://localhost:8000/extension/download](http://localhost:8000/extension/download) (zip)
- **Manual** → `chrome://extensions` → Developer mode → **Load unpacked** → this repo root (folder with `manifest.json`)

Browsers cannot auto-install extensions from a website; use **Load unpacked** or the Chrome Web Store.

1. `chrome://extensions/` → **Load unpacked** → select this repo root
2. Extension API URL is preset in `config.js` (production by default; local zips use `EXTENSION_API_BASE_URL` from `backend/.env`)
3. Open a LinkedIn/Upwork **job detail page**
4. Extension icon → **Open Assistant on This Page**
5. Sidebar → generate **Proposal**, **Cover letter**, **Questions**, or **Resume highlights** independently

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/analyze-job` | RAG + LLM outputs; optional `artifacts` for proposal, cover letter, questions, or resume bullets only |
| POST | `/retrieve` | Pinecone retrieval only |
| POST | `/generate-resume` | RAG + full `resume_markdown` |
| GET/POST/PUT/DELETE | `/case-studies` | Knowledge base CRUD |
| POST | `/case-studies/bulk` | Import up to 50 case studies |
| GET/POST/PUT/DELETE | `/candidates` | Team candidates (name, skills, contact) |
| GET | `/extension/download` | Zip of Chrome extension for sideload install |
| GET | `/extension/info` | Version, folder path, install note |

---

## Verification

```bash
cd backend && source venv/bin/activate && python -m app.scripts.verify
```

---

## Deploy on Railway

Two services: **API** (repo root) and **Streamlit control panel** (`backend/`). See [backend/RAILWAY.md](backend/RAILWAY.md) for root directories, config files (`railway.api.toml`, `railway.streamlit.toml`), and required environment variables.

## Privacy

Job text is sent only to your backend. Gemini and Pinecone use your API keys; the extension has no AI credentials.
