# AI Sprint Copilot

FastAPI backend plus a **FastMCP** server that exposes sprint tools (GitHub, Plane, team activity) to agents and IDEs. Follow the sections **top to bottom**; each step assumes the previous ones are done.

---

## At a glance — do this in order

| Step | What | When you are done |
|------|------|-------------------|
| 1 | [Prerequisites](#1-prerequisites) | Python 3.10+, optional Ollama |
| 2 | [Project + virtualenv](#2-project-and-python-environment) | `venv` active, dependencies installed |
| 3 | [`.env` file](#3-environment-variables-env) | All required variables set (see table) |
| 4 | [Plane](#4-plane-setup) | `PLANE_*` filled; `/plane/tasks` works |
| 5 | [GitHub](#5-github-setup) | `GITHUB_*` filled; `/github/test` works |
| 6 | [Ollama (optional, for LLM modes)](#6-ollama-optional) | `ollama list` shows your model |
| 7 | [Backend](#7-run-the-backend) | `http://127.0.0.1:8000/docs` loads |
| 8 | [MCP server](#8-mcp-server-fastmcp) | stdio server runs; tools listed |
| 9 | [Verify integrations](#9-verify-endpoints-one-by-one) | Each GET/POST returns expected shape |
| 10 | [Tests](#10-tests) | `pytest tests/integration` passes |

---

## 1. Prerequisites

- **Python** 3.10 or newer recommended.
- **Git** (clone/update the repo as you normally do).
- **Ollama** — only if you use LLM-backed modes (`mode=llm`, ReAct, etc.). Rule-only flows work without it.

---

## 2. Project and Python environment

From the directory that contains this `README.md` (repository root):

**Linux / macOS**

```bash
cd /path/to/ai-sprint-copilot
python3 -m venv venv
source venv/bin/activate
pip install -U pip
```

**Windows (PowerShell)**

```powershell
cd D:\path\to\ai-sprint-copilot
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -U pip
```

**Dependencies**

If your tree includes `requirements.txt`:

```bash
pip install -r requirements.txt
```

If it does not, install what this codebase imports (minimal set):

```bash
pip install "fastapi>=0.100" "uvicorn[standard]>=0.23" python-dotenv requests PyGithub fastmcp pytest
```

---

## 3. Environment variables (`.env`)

Create a file named `.env` in the **repository root** (same folder as `scripts/`). The app loads it via `python-dotenv` in `scripts/backend/config.py`.

### Required for real GitHub + Plane calls

| Variable | Purpose |
|----------|---------|
| `GITHUB_TOKEN` | GitHub personal access token with repo read access. |
| `GITHUB_REPO` | Repository in `owner/name` form (e.g. `octocat/Hello-World`). |
| `PLANE_API_KEY` | Plane API key (`X-API-Key` for `https://api.plane.so/api/v1`). |
| `PLANE_WORKSPACE_SLUG` | Workspace slug from Plane. |
| `PLANE_PROJECT_ID` | Project UUID from Plane (used in work-items URL). |

### Optional (defaults shown)

| Variable | Default | Purpose |
|----------|---------|---------|
| `LLM_PROVIDER` | `ollama` | LLM backend selection in app code. |
| `OLLAMA_MODEL` | `qwen3:8b` | Model name for Ollama chat. |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API base URL. |

Example skeleton (replace values, do not commit real secrets):

```env
GITHUB_TOKEN=ghp_xxxxxxxx
GITHUB_REPO=your-org/your-repo

PLANE_API_KEY=plane_api_xxxxxxxx
PLANE_WORKSPACE_SLUG=your-workspace
PLANE_PROJECT_ID=uuid-from-plane

# Optional — only if you use LLM modes
# OLLAMA_MODEL=qwen3:8b
# OLLAMA_HOST=http://localhost:11434
```

---

## 4. Plane setup

1. In [Plane](https://plane.so), open your workspace and project.
2. Create or open **Settings → API keys** (or your deployment’s equivalent) and create an API key → put it in `PLANE_API_KEY`.
3. **Workspace slug**: from the URL or workspace settings → `PLANE_WORKSPACE_SLUG`.
4. **Project ID**: UUID of the project (often visible in the Plane UI or API) → `PLANE_PROJECT_ID`.

The HTTP client uses `https://api.plane.so/api/v1` (see `integrations/plane/plane_client.py`).

After the backend is running ([section 7](#7-run-the-backend)), check:

```http
GET http://127.0.0.1:8000/plane/tasks
```

You should get JSON with a `tasks` list (may be empty if the project has no work items).

---

## 5. GitHub setup

1. Create a **fine-grained or classic** PAT with read access to the target repository.
2. Set `GITHUB_TOKEN` and `GITHUB_REPO=owner/repo`.

Then (with backend running):

```http
GET http://127.0.0.1:8000/github/test
```

Expected shape includes `commits`, `pull_requests`, and `contributors` arrays (they may be empty on a quiet repo).

---

## 6. Ollama (optional)

Only needed when calling endpoints with **`mode=llm`** or ReAct flows that hit the local LLM.

```bash
ollama serve          # if not already running as a service
ollama pull qwen3:8b  # or match OLLAMA_MODEL in .env
ollama list
```

Check the API:

```bash
curl http://localhost:11434/api/tags
```

---

## 7. Run the backend

From repo root, with `venv` activated:

```bash
uvicorn scripts.backend.app:app --reload
```

Open **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Root check:

```http
GET http://127.0.0.1:8000/
```

---

## 8. MCP server (FastMCP)

The MCP process uses **stdio** transport. Run it in a **separate terminal** from `uvicorn` (both may import backend code; the MCP server does not replace the HTTP API).

```bash
python -m scripts.mcp_server.server
```

You should see startup output mentioning **FastMCP**, **AI Sprint Copilot**, and `transport=stdio`.

**Inspect tools (CLI)**

```bash
fastmcp inspect scripts/mcp_server/server.py
```

Expected tool names include: `get_commits`, `get_pull_requests`, `get_tasks`, `get_team_activity`.

**Quick Python check**

```bash
python -c "from scripts.mcp_server.tools import tool_get_tasks; print(tool_get_tasks())"
```

### Wire MCP into Cursor (example)

In Cursor, add an MCP server that runs the module above. Point **`cwd`** at this repo and use the same interpreter/venv as your installs. Example shape (paths are yours to adjust):

```json
{
  "mcpServers": {
    "ai-sprint-copilot": {
      "command": "python",
      "args": ["-m", "scripts.mcp_server.server"],
      "cwd": "/absolute/path/to/ai-sprint-copilot"
    }
  }
}
```

If `python` is not the venv binary, use the full path to `venv/bin/python` (Linux/macOS) or `venv\Scripts\python.exe` (Windows).

---

## 9. Verify endpoints (one by one)

With **only** the backend running, you can walk through these in Swagger or any HTTP client.

| Order | Method | Path | Notes |
|-------|--------|------|--------|
| 1 | GET | `/github/test` | GitHub wiring |
| 2 | GET | `/plane/tasks` | Plane wiring |
| 3 | GET | `/context` | Unified sprint context (`developers`, `activity`, `tasks`, `pull_requests`) |
| 4 | POST | `/summary` | `mode=rule` or `mode=llm` |
| 5 | POST | `/standup` | same modes |
| 6 | POST | `/risk` | same modes |
| 7 | POST | `/react` | e.g. body `{"question": "What is sprint status?"}` |

**Unified context example response shape**

```json
{
  "developers": [],
  "activity": [],
  "tasks": [],
  "pull_requests": []
}
```

Empty arrays are normal until data exists.

---

## 10. Tests

Run a single integration file:

```bash
python -m pytest tests/integration/test_github.py -v
python -m pytest tests/integration/test_plane.py -v
python -m pytest tests/integration/test_context.py -v
python -m pytest tests/integration/test_summary.py -v
python -m pytest tests/integration/test_standup.py -v
python -m pytest tests/integration/test_risk.py -v
python -m pytest tests/integration/test_react.py -v
python -m pytest tests/integration/test_llm.py -v
```

All integration tests:

```bash
python -m pytest tests/integration -v
```

---

## 11. Full run sequence (cheat sheet)

1. Activate `venv` and `cd` to repo root.
2. Ensure `.env` is complete (Plane + GitHub at minimum).
3. Terminal A: `uvicorn scripts.backend.app:app --reload`
4. Terminal B (optional): `python -m scripts.mcp_server.server` or attach via Cursor MCP config.
5. If using LLM: `ollama serve` and a pulled model matching `OLLAMA_MODEL`.
6. Open `/docs` and hit the verification table in [section 9](#9-verify-endpoints-one-by-one).

---

## 12. Git quick reference

```bash
git add .
git commit -m "Your message"
git push origin main
```

Tag example:

```bash
git tag sprint2-complete
git push origin sprint2-complete
```

---

## Project map (where things live)

| Area | Location |
|------|----------|
| FastAPI app | `scripts/backend/app.py` |
| Config / env | `scripts/backend/config.py` |
| Plane client | `scripts/integrations/plane/plane_client.py` |
| GitHub client | `scripts/integrations/github/github_client.py` |
| MCP entry | `scripts/mcp_server/server.py`, `scripts/mcp_server/tools.py` |
| Agents | `scripts/agents/` |
| Frontend (placeholder) | `scripts/frontend/` |
| Session memory (placeholder) | `scripts/memory/` |
| Application code | `scripts/` |
| Integration tests | `tests/integration/` |
| Sprint plans / deeper notes | `plans/README.md` |

---

Sprint coverage in this repo includes GitHub, Plane, unified context, FastMCP tools, summary / standup / risk agents, ReAct + MCP, and optional local LLM via Ollama.


