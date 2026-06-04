# Railway deployment

Deploy **two services** from this repo. Railway uses one config file per service (not a single multi-service manifest).

## Services

| Service | Root directory | Config file | Public URL use |
|---------|----------------|-------------|----------------|
| **bd-api** | `/` (repo root) | `/backend/railway.api.toml` | Extension zip (`EXTENSION_API_BASE_URL`); Streamlit `STREAMLIT_URL` |
| **bd-control-panel** | `/backend` | `/backend/railway.streamlit.toml` | Browser UI; API `STREAMLIT_URL` (admin redirect) |

The API must use the **repo root** as its root directory so `/extension/download` can read `manifest.json` and extension assets from the parent folder.

## Setup (dashboard)

1. Create a Railway project and connect this GitHub repo.
2. Add service **bd-api**:
   - **Root Directory**: leave empty or `/`
   - **Config file**: `/backend/railway.api.toml`
3. Add service **bd-control-panel**:
   - **Root Directory**: `/backend`
   - **Config file**: `/backend/railway.streamlit.toml`
4. Generate a public domain for each service (Settings → Networking).

## Environment variables

Set these in each service’s **Variables** tab (do not commit secrets).

### bd-api

| Variable | Required | Notes |
|----------|----------|--------|
| `GEMINI_API_KEY` | Yes | |
| `PINECONE_API_KEY` | Yes | |
| `PINECONE_INDEX_NAME` | No | Default `bd-case-studies` |
| `PINECONE_NAMESPACE` | No | Default `case-studies` |
| `STREAMLIT_URL` | Yes | Public control panel URL, e.g. `https://bd-control-panel.up.railway.app` |
| `EXTENSION_API_BASE_URL` | Recommended | Baked into downloaded extension `config.js`; default `https://bd-api-production.up.railway.app` |
| `DATABASE_URL` | Recommended | Use Railway **PostgreSQL** or a **volume** for SQLite (see below) |
| `GEMINI_MODEL` | No | See `.env.example` |

### bd-control-panel

| Variable | Required | Notes |
|----------|----------|--------|
| `API_BASE_URL` | Yes | Public API URL, e.g. `https://bd-api.up.railway.app` |
| `STREAMLIT_ADMIN_USERNAME` | Yes | |
| `STREAMLIT_ADMIN_PASSWORD` | Yes | |
| `STREAMLIT_AUTH_SECRET` | Recommended | Cookie signing; defaults to password if unset |

After both URLs exist, set `API_BASE_URL` on the panel and `STREAMLIT_URL` on the API so redirects and HTTP calls match production.

## Database

Default SQLite (`sqlite:///./bd_assistant.db`) is **ephemeral** on Railway unless you attach storage.

**Options:**

1. **PostgreSQL** (recommended): add Railway Postgres, set `DATABASE_URL` on **bd-api** to the provided `DATABASE_URL` (SQLAlchemy accepts `postgresql://` URLs).
2. **Volume**: mount a volume (e.g. `/data`) on **bd-api**, set `DATABASE_URL=sqlite:////data/bd_assistant.db`, and run seed once:  
   `python -m app.scripts.seed` (Railway shell or one-off command).

Pinecone remains the vector store; seed or import case studies after first deploy.

## Chrome extension

Re-download the extension zip from the control panel or `GET /extension/download` after deploy. The API URL is fixed in `config.js` (from `EXTENSION_API_BASE_URL` / `STREAMLIT_URL` on **bd-api**); there is no settings page.

The control panel deploys only `backend/`; extension assets live at the **repo root** on **bd-api**. The Streamlit **Chrome Extension** page downloads the zip via `API_BASE_URL` (`/extension/download`) when `manifest.json` is not on disk.

## Health checks

- API: `GET /health`
- Streamlit: `GET /_stcore/health` (configured in `railway.streamlit.toml`)

## CLI (optional)

```bash
railway link
railway up --service bd-api
railway up --service bd-control-panel
```

Use the same root directories and config file paths as in the table above when creating services in the dashboard.
