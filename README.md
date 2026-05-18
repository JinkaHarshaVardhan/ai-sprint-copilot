# AI Sprint Copilot

## Current Status

Project progress:

Sprint 1

Completed:

Day 1:
✓ GitHub integration

Day 2:
✗ FastMCP tool server NOT implemented

Day 3:
✓ Plane integration

Day 4:
✓ Unified sprint context
✓ Merge layer

Day 5:
✓ Integration tests

Current state:

GitHub

+

Plane

↓

Merge Layer

↓

Sprint Context

↓

GET /context

Working APIs:

GET /

GET /github/test

GET /plane/tasks

GET /context

---

# Existing Integrations

## GitHub

Implemented:

get_commits()

get_pull_requests()

get_contributors()

Uses:

PyGithub

Environment:

GITHUB_TOKEN=

GITHUB_REPO=

Verified using:

calculator-demo repository

Current output:

commits

contributors

PRs

---

## Plane

Implemented:

get_tasks()

Returns:

title

assignee

deadline

sprint_state

Environment:

PLANE_API_KEY=

PLANE_WORKSPACE_SLUG=

PLANE_PROJECT_ID=

Verified.

Tasks appear inside:

GET /plane/tasks

Merged into:

GET /context

---

# Existing Structure

backend/

app.py

config.py

models/
sprint_context.py

routes/

github_routes.py

plane_routes.py

context_routes.py

services/

github_service.py

plane_service.py

context_service.py

merge_service.py

integrations/

github/
github_client.py

plane/
plane_client.py

tests/

integration/

test_github.py

test_plane.py

test_context.py

---

# IMPORTANT

DO NOT MODIFY:

GitHub integration

Plane integration

Merge layer

Tests

These modules are already working.

---

# NEXT TASK

Continue Sprint 1 Day 2.

Implement FastMCP.

Goal:

Expose internal services as MCP tools.

Create:

mcp_server/

server.py

tools.py

---

# Required MCP Tools

Tool 1:

get_commits

Source:

github_service.get_commits()

Return:

{
  "commits":[]
}

---

Tool 2:

get_pull_requests

Source:

github_service.get_pull_requests()

Return:

{
   "pull_requests":[]
}

---

Tool 3:

get_tasks

Source:

plane_service.get_tasks()

Return:

{
   "tasks":[]
}

---

Tool 4:

get_team_activity

Use:

merged context

Return:

{
   "developers":[],

   "activity":[]
}
}

Developers:

contributors

Activity:

commits

tasks

---

# Install

Use:

pip install fastmcp

Do NOT use old MCP packages.

---

# Verification

After implementation:

Run:

uvicorn backend.app:app --reload

Verify:

MCP tools return JSON.

Test:

get_commits

get_pull_requests

get_tasks

get_team_activity

---

# After MCP completion

Start Sprint 2.

Sprint 2 Day 6:

Summary Agent

Create:

agents/summary/

summary_agent.py

summary_prompt.py

backend/routes/summary_routes.py

Endpoint:

POST /summary

Input:

build_context()

Output:

completed_work

in_progress_tasks

pending_tasks

blockers

sprint_health

Use rule-based logic first.

No Claude yet.

---

Sprint 2 Day 7:

Standup generator

POST /standup

Generate:

Yesterday

Today

Blockers

---

Sprint 2 Day 8:

Risk engine

Detect:

stale PR

inactive contributor

overdue task

review bottlenecks

---

Sprint 2 Day 9:

ReAct reasoning

Thought

↓

Action

↓

Observation

↓

Answer

Use MCP tools.

---

Sprint 2 Day 10:

Prompt tuning

Claude integration

---

STOP after MCP implementation.

Do not implement AI agents yet.