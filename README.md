# AI Sprint Copilot

## Project Type

AI Sprint Copilot is an AI-powered engineering intelligence and sprint management assistant.

The system connects engineering tools and project sources:

- GitHub repositories
- Pull Requests
- Contributors
- Sprint tasks
- Plane project management
- Team activity

The system analyzes engineering activity and later generates:

- Sprint summaries
- Standups
- Risk reports
- Sprint health analysis
- ReAct reasoning traces
- Chat responses
- Engineering insights

---

# Problem Statement

Software teams usually work across multiple systems.

GitHub stores:

- commits
- branches
- pull requests
- contributors
- review activity

Plane stores:

- sprint tasks
- assignees
- deadlines
- issue status

Current problem:

Team leads manually check:

GitHub

↓

PR reviews

↓

Tasks

↓

Standups

↓

Sprint reports

This project automates everything.

Example:

User asks:

```text
What is sprint status?
```

Expected future output:

```text
Sprint Health: Moderate

Completed:
- GitHub integration
- Backend APIs

Delayed:
- Risk engine

Risks:
- PR #24 stale
- Task overdue

Recommendation:
Prioritize review process
```

---

# Project Architecture

GitHub Repository
(commits + PRs + contributors)

            +

Plane
(tasks + sprint state)

            ↓

Integration Layer

            ↓

Normalizer Layer

            ↓

Sprint Context Object

            ↓

AI Agents

Summary Agent

Standup Agent

Risk Agent

ReAct Agent

            ↓

LangGraph Workflow

            ↓

Chat API

            ↓

Frontend

---

# Technology Stack

Backend:

- Python
- FastAPI
- Pydantic

Integrations:

- GitHub API
- Plane API
- FastMCP (future)

AI:

- Claude API
- LangChain
- LangGraph
- ReAct agents

Storage:

Phase 1:

- JSON
- In-memory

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
- Cloud deployment later

---

# External Sources Used

## GitHub API

Purpose:

Pull engineering activity.

Used for:

- commits
- pull requests
- contributors

Python package:

```python
PyGithub
```

Environment:

```env
GITHUB_TOKEN=
GITHUB_REPO=
```

Current example:

```env
GITHUB_REPO=harshavardhaneros/calculator-demo
```

---

## Plane API

Purpose:

Pull sprint information.

Used for:

- tasks
- deadlines
- assignees
- sprint state

Environment:

```env
PLANE_API_KEY=
PLANE_PROJECT_ID=
```

Not implemented yet.

Planned Sprint:

```text
Sprint 1 Day 3
```

---

## Claude API

Purpose:

AI reasoning.

Future modules:

- summary generation
- standup generation
- risk analysis

Environment:

```env
ANTHROPIC_API_KEY=
```

Not implemented.

Planned:

Sprint 2

---

## LangGraph

Purpose:

Agent orchestration.

Future flow:

User Query

↓

Intent Detection

↓

Tool Call

↓

Reasoning

↓

Answer

Planned:

Sprint 3

---

# Current Project Status

Current Sprint:

```text
Sprint 1
```

Current Day:

```text
Day 1 COMPLETE
```

Status:

GitHub integration working.

---

# Implemented Modules

## FastAPI Backend

File:

```text
backend/app.py
```

Working:

```python
FastAPI()
```

Endpoint:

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

## GitHub Integration Layer

Files:

```text
integrations/github/github_client.py

backend/services/github_service.py

backend/routes/github_routes.py
```

Implemented:

```python
get_commits()

get_pull_requests()

get_contributors()
```

Uses:

```python
Github(
    GITHUB_TOKEN
)
```

Endpoint:

```text
GET /github/test
```

Current output:

```json
{
    "commits":[
        {
            "message":
            "Initial calculator project",

            "author":
            "harshavardhaneros"
        }
    ],

    "pull_requests":[],

    "contributors":[
        {
            "name":
            "harshavardhaneros"
        }
    ]
}
```

GitHub integration verified.

DO NOT REBUILD.

---

# Folder Structure

Current:

```text
ai-sprint-copilot/

backend/
│
├── app.py
├── config.py
│
├── routes/
│   └── github_routes.py
│
└── services/
    └── github_service.py

integrations/
│
└── github/
    └── github_client.py

agents/

frontend/

workflow/

memory/

tests/

docs/

README.md
```

Future structure:

```text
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
│   ├── context_routes.py
│   └── chat_routes.py
│
└── services/
    ├── github_service.py
    ├── plane_service.py
    ├── context_service.py
    └── merge_service.py

integrations/
│
├── github/
│
└── plane/

agents/
│
├── summary/
├── standup/
├── risk/
└── react/

workflow/

frontend/

memory/

tests/
```

---

# Sprint Roadmap

## Sprint 1

Goal:

Backend foundation.

---

## Sprint 1 Day 1

DONE

Implemented:

GitHub integration.

Completed:

- get_commits()
- get_pull_requests()
- get_contributors()

Endpoint:

```text
GET /github/test
```

Status:

Completed.

---

## Sprint 1 Day 2

TO IMPLEMENT

Goal:

Unified Sprint Context.

Create:

```text
backend/models/sprint_context.py

backend/services/context_service.py

backend/routes/context_routes.py
```

Model:

```python
SprintContext

commits

pull_requests

contributors

tasks
```

Endpoint:

```text
GET /context
```

Expected:

```json
{
    "commits":[],

    "pull_requests":[],

    "contributors":[],

    "tasks":[]
}
```

Tasks empty for now.

No Plane integration yet.

---

## Sprint 1 Day 3

Goal:

Plane integration.

Create:

```text
integrations/plane/

backend/services/plane_service.py

backend/routes/plane_routes.py
```

Implement:

```python
get_tasks()
```

Return:

- task title
- assignee
- deadline
- sprint state

Endpoint:

```text
GET /plane/tasks
```

---

## Sprint 1 Day 4

Goal:

Merge Layer.

Create:

```text
backend/services/merge_service.py
```

Responsibilities:

Merge:

GitHub

+

Plane

Into:

Unified Sprint Context

Return:

```json
{
    "developers":[],

    "activity":[],

    "tasks":[],

    "pull_requests":[]
}
```

Update:

```text
GET /context
```

Use merged data.

---

## Sprint 1 Day 5

Goal:

Integration testing.

Create:

```text
tests/integration/

test_context.py

test_github.py

test_plane.py
```

Verify:

GitHub

↓

Plane

↓

Merge

↓

Context

Flow works.

---

# Sprint 2

DO NOT IMPLEMENT NOW

Future AI modules:

Summary Agent:

```text
POST /summary
```

Standup Agent:

```text
POST /standup
```

Risk Engine:

```text
POST /risk
```

ReAct Agent:

```text
POST /react
```

---

# Sprint 3

DO NOT IMPLEMENT NOW

Future work:

- Chat interface
- Memory
- LangGraph
- ReAct workflow
- Frontend
- Demo

---

# Environment Variables

Current:

```env
GITHUB_TOKEN=
GITHUB_REPO=
```

Future:

```env
GITHUB_TOKEN=

GITHUB_REPO=

PLANE_API_KEY=

PLANE_PROJECT_ID=

ANTHROPIC_API_KEY=
```

---

# Cursor Instructions

Read current code.

DO NOT overwrite:

```text
backend/app.py

backend/config.py

backend/routes/github_routes.py

backend/services/github_service.py

integrations/github/github_client.py
```

Continue ONLY from:

```text
Sprint 1 Day 2
```

Implementation order:

1.

SprintContext model

2.

Context service

3.

Context route

4.

GET /context

5.

Plane integration

6.

Merge service

7.

Integration tests

STOP after Sprint 1.

DO NOT build:

- AI agents
- LangGraph
- Chat
- ReAct
- Frontend

Use:

- FastAPI
- Pydantic
- Service pattern
- Integration layer pattern
- Modular architecture

---

# Current Working APIs

```text
GET /

GET /github/test
```

---

# Sprint 1 Completion Target

GitHub

↓

Plane

↓

Merge Layer

↓

SprintContext

↓

GET /context