# AI Sprint Copilot

## Project Overview

AI Sprint Copilot is an AI-powered engineering intelligence platform.

The system connects project sources like:

- GitHub
- Plane
- Pull Requests
- Sprint Tasks
- Contributors
- Engineering activity

and produces:

- Sprint summaries
- Standup reports
- Risk detection
- Sprint health analysis
- ReAct reasoning traces
- Chat-based project interaction

Example:

User:

```text
What is sprint status?
```

Output:

```text
Sprint Health: Moderate

Completed:
- GitHub integration
- Backend setup

Delayed:
- Risk module

Risks:
- PR #12 stale
- Backend task overdue
```

---

# Current Project Status

Current Sprint:

```text
Sprint 1
```

Current Progress:

```text
Sprint 1 Day 1 COMPLETED
```

---

# Completed Work

## Repository Setup

Project repository:

```text
ai-sprint-copilot
```

Current structure:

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
.gitignore
```

---

## Implemented Features

### FastAPI Backend

Implemented:

```python
FastAPI app
```

File:

```text
backend/app.py
```

Working endpoint:

```text
GET /
```

Returns:

```json
{
   "message":"AI Sprint Copilot Running"
}
```

---

### GitHub Integration

Implemented:

```python
get_commits()

get_pull_requests()

get_contributors()
```

Files:

```text
backend/services/github_service.py

integrations/github/github_client.py
```

GitHub API connection:

```python
Github(
    GITHUB_TOKEN
)
```

Current endpoint:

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

GitHub integration verified and working.

---

## Environment Variables

Current `.env`

```env
GITHUB_TOKEN=

GITHUB_REPO=harshavardhaneros/calculator-demo
```

---

# IMPORTANT

Cursor should NOT rebuild completed modules.

DO NOT touch:

```text
backend/app.py

backend/config.py

backend/routes/github_routes.py

backend/services/github_service.py

integrations/github/github_client.py
```

Only extend existing implementation.

---

# Implementation Plan Starting Now

Current point:

```text
Sprint 1 Day 2
```

Goal:

Build unified sprint context layer.

---

# Sprint 1 Day 2

## Task

Create:

Unified Sprint Context

Purpose:

Merge GitHub information into one object.

Create folders:

```text
backend/models/

backend/services/

backend/routes/
```

Create files:

```text
backend/models/sprint_context.py

backend/services/context_service.py

backend/routes/context_routes.py
```

Expected model:

```python
SprintContext

commits

pull_requests

contributors

tasks
```

Expected endpoint:

```text
GET /context
```

Output:

```json
{
   "commits":[],

   "pull_requests":[],

   "contributors":[],

   "tasks":[]
}
```

Tasks should be empty for now.

No Plane integration yet.

---

# Sprint 1 Day 3

Goal:

Plane integration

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

Pull:

- tasks
- assignees
- deadlines
- sprint status

Create endpoint:

```text
GET /plane/tasks
```

Expected:

```json
{
   "tasks":[]
}
```

---

# Sprint 1 Day 4

Goal:

Normalizer

Merge:

GitHub

+

Plane

Into:

Unified sprint object

Create:

```text
backend/services/merge_service.py
```

Responsibilities:

Map:

GitHub commits

↓

Developers

Plane tasks

↓

Sprint items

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

to use merged data.

---

# Sprint 1 Day 5

Goal:

Integration testing

Create:

```text
tests/integration/

tests/test_context.py

tests/test_github.py

tests/test_plane.py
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

Future modules:

## Summary Agent

Folder:

```text
agents/summary/
```

Endpoints:

```text
POST /summary
```

Outputs:

- completed work
- blockers
- sprint health

---

## Standup Agent

Folder:

```text
agents/standup/
```

Endpoint:

```text
POST /standup
```

Outputs:

Yesterday

Today

Blockers

---

## Risk Engine

Folder:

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

---

## ReAct Agent

Folder:

```text
agents/react/
```

Endpoint:

```text
POST /react
```

Flow:

```text
Thought

↓

Action

↓

Observation

↓

Answer
```

---

# Sprint 3

DO NOT IMPLEMENT NOW

Future work:

- Chat interface
- Memory
- LangGraph
- Workflow orchestration
- Frontend
- Demo

---

# Cursor Instructions

Read current codebase.

DO NOT overwrite completed GitHub integration.

Continue ONLY from:

```text
Sprint 1 Day 2
```

Implement in order:

1. SprintContext model

2. Context service

3. Context route

4. GET /context

5. Plane integration

6. Merge layer

7. Integration tests

Keep architecture modular.

Use:

- FastAPI
- Pydantic
- Service layer pattern
- Integration layer pattern

Avoid implementing AI agents until Sprint 2.

---

# Current Working APIs

```text
GET /

GET /github/test
```

---

# Target After Sprint 1

Working flow:

GitHub

↓

Plane

↓

Merge

↓

SprintContext

↓

GET /context