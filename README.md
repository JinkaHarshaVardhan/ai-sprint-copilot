# AI Sprint Copilot

## Overview

AI Sprint Copilot is an AI-powered engineering intelligence and sprint management system.

The platform connects engineering activity from:

- GitHub
- Plane
- Pull Requests
- Sprint tasks
- Contributors
- Team activity

and later generates:

- Sprint summaries
- Standups
- Risk reports
- Sprint health
- ReAct reasoning traces
- Chat responses
- Engineering insights

---

# Problem Statement

Engineering teams usually track work across multiple systems.

GitHub contains:

- commits
- branches
- pull requests
- contributors
- reviews

Plane contains:

- tasks
- sprint states
- assignees
- deadlines

Current workflow:

GitHub

↓

PR review

↓

Sprint board

↓

Standup notes

↓

Manual reports

This project automates that process.

Future example:

User:

```text
What is sprint status?
```

System:

```text
Sprint Health: GOOD

Completed:
- Fix divide by zero bug

In Progress:
- Implement subtraction operation

Pending:
- Dark theme support

Risks:
- PR #12 stale
```

---

# Architecture

GitHub
(commits + PRs + contributors)

        +

Plane
(tasks + sprint state)

        ↓

Integration Layer

        ↓

Merge Layer

        ↓

Sprint Context

        ↓

FastMCP Tool Layer

        ↓

AI Layer

Summary Agent

Standup Agent

Risk Agent

ReAct Agent

        ↓

LangGraph

        ↓

Chat API

        ↓

Frontend

---

# Tech Stack

Backend:

- Python
- FastAPI
- Pydantic

Integrations:

- PyGithub
- Plane REST API
- FastMCP

AI:

- Claude API (future)
- LangChain (future)
- LangGraph (future)
- ReAct

Storage:

Phase 1:

- JSON
- Memory

Phase 2:

- SQLite

Phase 3:

- ChromaDB

Frontend:

- React

Testing:

- pytest

Deployment:

- Docker
- Cloud later

---

# External Sources

## GitHub

Purpose:

Engineering activity source.

Used for:

- commits
- pull requests
- contributors

Environment:

```env
GITHUB_TOKEN=

GITHUB_REPO=
```

Example:

```env
GITHUB_REPO=harshavardhaneros/calculator-demo
```

---

## Plane

Purpose:

Sprint task source.

Used for:

- task title
- assignee
- deadline
- state

Environment:

```env
PLANE_API_KEY=

PLANE_WORKSPACE_SLUG=

PLANE_PROJECT_ID=
```

---

## Claude (future)

Environment:

```env
ANTHROPIC_API_KEY=
```

Not implemented yet.

---

# Current Status

Current Sprint:

```text
Sprint 1 COMPLETE
```

Completed:

✓ GitHub integration

✓ Plane integration

✓ Merge layer

✓ Unified Sprint Context

✓ Integration tests

✓ FastMCP tool server

---

# Implemented APIs

## Root

```text
GET /
```

Returns:

```json
{
   "message":
   "AI Sprint Copilot Running"
}
```

---

## GitHub

```text
GET /github/test
```

Returns:

```json
{
   "commits":[],

   "pull_requests":[],

   "contributors":[]
}
```

Source:

github_service.py

---

## Plane

```text
GET /plane/tasks
```

Returns:

```json
{
   "tasks":[]
}
```

Source:

plane_service.py

---

## Context

```text
GET /context
```

Returns merged data:

```json
{
   "developers":[],

   "activity":[],

   "tasks":[],

   "pull_requests":[]
}
```

Source:

merge_service.py

---

# FastMCP

Implemented.

Files:

```text
mcp_server/

server.py

tools.py
```

Registered tools:

### Tool 1

```python
get_commits()
```

Returns:

```json
{
   "commits":[]
}
```

---

### Tool 2

```python
get_pull_requests()
```

Returns:

```json
{
   "pull_requests":[]
}
```

---

### Tool 3

```python
get_tasks()
```

Returns:

```json
{
   "tasks":[]
}
```

---

### Tool 4

```python
get_team_activity()
```

Returns:

```json
{
   "developers":[],

   "activity":[]
}
```

---

Run MCP:

```bash
python -m mcp_server.server
```

Or:

```bash
fastmcp run mcp_server.server:mcp
```

---

# Current Folder Structure

```text
ai-sprint-copilot/

backend/
│
├── app.py
├── config.py
│
├── models/
│   └── sprint_context.py
│
├── routes/
│   ├── github_routes.py
│   ├── plane_routes.py
│   └── context_routes.py
│
├── services/
│   ├── github_service.py
│   ├── plane_service.py
│   ├── context_service.py
│   └── merge_service.py
│
integrations/
│
├── github/
│   └── github_client.py
│
└── plane/
    └── plane_client.py

mcp_server/
│
├── server.py
└── tools.py

tests/
│
└── integration/
    ├── test_github.py
    ├── test_plane.py
    └── test_context.py

agents/

frontend/

workflow/

memory/
```

---

# Sprint 2 Plan

Sprint 1 complete.

Move to AI layer.

---

## Day 6 — Summary Agent

Goal:

Generate sprint summary.

Create:

```text
agents/summary/

summary_agent.py

summary_prompt.py

backend/routes/

summary_routes.py

tests/integration/

test_summary.py
```

Endpoint:

```text
POST /summary
```

Input:

build_context()

Output:

```json
{
   "sprint_health":"GOOD",

   "completed_work":[],

   "in_progress_tasks":[],

   "pending_tasks":[],

   "blockers":[]
}
```

Rules:

Done → completed

In Progress → in progress

Todo → pending

Blockers:

empty initially

Health:

GOOD:

≥1 completed task

MODERATE:

only In Progress

AT_RISK:

all Todo

No Claude.

Rule-based only.

---

## Day 7 — Standup Agent

Create:

```text
agents/standup/
```

Endpoint:

```text
POST /standup
```

Generate:

```text
Yesterday:
Added addition operation

Today:
Implement subtraction operation

Blockers:
None
```

Use:

commits

tasks

contributors

No LLM yet.

---

## Day 8 — Risk Engine

Create:

```text
agents/risk/
```

Endpoint:

```text
POST /risk
```

Detect:

- stale PR
- inactive contributor
- overdue tasks
- review bottlenecks

Output:

```json
{
   "risk":"MEDIUM",

   "alerts":[]
}
```

---

## Day 9 — ReAct Layer

Create:

```text
agents/react/
```

Use MCP tools.

Flow:

Thought

↓

Action

↓

Observation

↓

Answer

Use:

get_commits

get_tasks

get_pull_requests

get_team_activity

No Claude yet.

---

## Day 10

Prompt tuning

Claude integration

Add:

```env
ANTHROPIC_API_KEY=
```

Only after rule-based system works.

---

# Sprint 3 (Future)

Not started.

Modules:

- Chat API
- Session memory
- LangGraph orchestration
- Frontend
- Demo

---

# Environment Variables

```env
GITHUB_TOKEN=

GITHUB_REPO=

PLANE_API_KEY=

PLANE_WORKSPACE_SLUG=

PLANE_PROJECT_ID=

ANTHROPIC_API_KEY=
```

---

# Cursor Instructions

Sprint 1 is COMPLETE.

DO NOT MODIFY:

- GitHub integration
- Plane integration
- Merge layer
- FastMCP
- Integration tests

Continue from:

```text
Sprint 2 Day 6
```

Implement order:

1. Summary Agent
2. Standup Agent
3. Risk Engine
4. ReAct layer
5. Claude integration

Stop after each sprint milestone.

No frontend yet.

No chat yet.

No LangGraph yet.

---

# Current Verified Flow

GitHub

↓

Plane

↓

Merge Layer

↓

Sprint Context

↓

FastMCP

↓

AI Layer (next)