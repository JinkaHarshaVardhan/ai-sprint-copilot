# AI Sprint Copilot — Command Reference (Setup → Sprint 2)

This document contains only the commands required to install, run, verify, and validate all features completed up to Sprint 2.

---

# 1. Environment Setup

Go to project:

```powershell
cd D:\AI_scrum_master\ai-sprint-copilot
```

Activate environment:

```powershell
D:\AI_scrum_master\venv_scrum\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Check installed packages:

```powershell
pip freeze
```

---

# 2. Start Backend

Run FastAPI:(This command is enough)

```powershell
uvicorn backend.app:app --reload
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

---

# 3. GitHub Integration (Sprint 1 Day 1)

Verify GitHub connection:

```text
GET /github/test
```

Expected:

```json
{
   "commits":[],
   "pull_requests":[],
   "contributors":[]
}
```

Run GitHub integration test:

```powershell
python -m pytest tests/integration/test_github.py -v
```

---

# 4. Plane Integration (Sprint 1 Day 3)

Verify Plane:

```text
GET /plane/tasks
```

Expected:

```json
{
   "tasks":[]
}
```

Run Plane tests:

```powershell
python -m pytest tests/integration/test_plane.py -v
```

---

# 5. Unified Sprint Context (Sprint 1 Day 4)

Verify context:

```text
GET /context
```

Expected:

```json
{
   "developers":[],
   "activity":[],
   "tasks":[],
   "pull_requests":[]
}
```

Run:

```powershell
python -m pytest tests/integration/test_context.py -v
```

---

# 6. Run All Integration Tests

Execute:

```powershell
python -m pytest tests/integration -v
```

---

# 7. FastMCP Server (Sprint 1 Day 2)

Start MCP:

```powershell
python -m mcp_server.server
```

Expected:

```text
FastMCP

AI Sprint Copilot

transport=stdio
```

Inspect:

```powershell
fastmcp inspect .\mcp_server\server.py
```

Verify tools:

```text
get_commits

get_pull_requests

get_tasks

get_team_activity
```

Direct tool verification:

Open Python:

```powershell
python
```

Tasks:

```python
from mcp_server.tools import tool_get_tasks

print(tool_get_tasks())
```

Commits:

```python
from mcp_server.tools import tool_get_commits

print(tool_get_commits())
```

---

# 8. Summary Agent (Sprint 2 Day 6)

Rule mode:

```text
POST /summary
mode=rule
```

LLM mode:

```text
POST /summary
mode=llm
```

Run tests:

```powershell
python -m pytest tests/integration/test_summary.py -v
```

---

# 9. Standup Agent (Sprint 2 Day 7)

Rule mode:

```text
POST /standup
mode=rule
```

LLM mode:

```text
POST /standup
mode=llm
```

Run tests:

```powershell
python -m pytest tests/integration/test_standup.py -v
```

---

# 10. Risk Engine (Sprint 2 Day 8)

Rule mode:

```text
POST /risk
mode=rule
```

LLM mode:

```text
POST /risk
mode=llm
```

Run tests:

```powershell
python -m pytest tests/integration/test_risk.py -v
```

---

# 11. ReAct + MCP (Sprint 2 Day 9)

Verify:

```text
POST /react
```

Example:

```json
{
   "question":"What is sprint status?"
}
```

Run tests:

```powershell
python -m pytest tests/integration/test_react.py -v
```

---

# 12. Ollama Setup (Sprint 2 Day 10)

Check models:

```powershell
ollama list
```

Pull model:

```powershell
ollama pull qwen3:8b
```

Optional:

```powershell
ollama pull qwen2.5:7b
```

Run model:

```powershell
ollama run qwen3:8b
```

Start server:

```powershell
ollama serve
```

Verify:

```powershell
curl http://localhost:11434/api/tags
```

---

# 13. Local LLM Verification

Summary:

```text
POST /summary
mode=llm
```

Standup:

```text
POST /standup
mode=llm
```

Risk:

```text
POST /risk
mode=llm
```

ReAct:

```text
POST /react
```

Example:

```json
{
   "question":"What is sprint status?"
}
```

Run tests:

```powershell
python -m pytest tests/integration/test_llm.py -v
```

---

# 14. Git Commands

Add:

```powershell
git add .
```

Commit:

```powershell
git commit -m "message"
```

Push:

```powershell
git push origin main
```

Create tag:

```powershell
git tag sprint2-complete
```

Push tag:

```powershell
git push origin sprint2-complete
```

---

# 15. Full Run Sequence

Activate:

```powershell
D:\AI_scrum_master\venv_scrum\Scripts\activate
```

Go project:

```powershell
cd D:\AI_scrum_master\ai-sprint-copilot
```

Run backend:

```powershell
uvicorn backend.app:app --reload
```

Run MCP:

```powershell
python -m mcp_server.server
```

Check Ollama:

```powershell
ollama list
```

Open:

```text
http://127.0.0.1:8000/docs
```

Verify:

```text
GET /github/test

GET /plane/tasks

GET /context

POST /summary

POST /standup

POST /risk

POST /react
```

Sprint 2 complete.