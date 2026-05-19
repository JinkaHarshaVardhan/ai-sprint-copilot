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

Read README.md.

Sprint 2 Day 6 is completed and verified.

Implement Sprint 2 Day 7 only.

Goal:

Build Standup Agent.

Create:

agents/

standup/

standup_agent.py

standup_prompt.py

backend/routes/

standup_routes.py

tests/integration/

test_standup.py

Register route in backend/app.py.

Create endpoint:

POST /standup

Use:

build_context()

Input:

commits

contributors

tasks

pull_requests

Output format:

[
   {
      "developer":"harshavardhaneros",

      "yesterday":[
         "Added addition operation"
      ],

      "today":[
         "Implement subtraction operation"
      ],

      "blockers":[]
   }
]

Rules:

Yesterday:

Use GitHub commit messages.

Today:

Tasks with state:

In Progress

Todo

Blockers:

empty list initially.

Generate standup per contributor.

Return list.

Use rule-based implementation.

No Claude.

No LangGraph.

No Chat.

No Risk engine.

No ReAct.

Add integration test:

tests/integration/test_standup.py

Verify POST /standup.

Stop after Standup Agent.

# Sprint 2 Day 8 — Risk Engine

Current status:

Sprint 1

✓ GitHub integration

✓ Plane integration

✓ Merge layer

✓ SprintContext

✓ FastMCP

Sprint 2

✓ Day 6 Summary Agent

✓ Day 7 Standup Agent

Current task:

Day 8 Risk Engine

---

## Goal

Detect engineering risks automatically.

Use:

build_context()

Input:

- commits
- contributors
- tasks
- pull_requests

Output:

{
   "risk_level":"LOW",

   "alerts":[]
}

---

## Create

agents/

risk/

risk_agent.py

risk_rules.py

backend/routes/

risk_routes.py

tests/integration/

test_risk.py

Register route in:

backend/app.py

Endpoint:

POST /risk

---

## Rule 1

Overdue Tasks

Condition:

deadline exists

deadline < current date

Alert:

{
   "type":"OVERDUE_TASK",

   "message":
   "Task overdue",

   "task":
   "<task title>"
}

---

## Rule 2

Stale PR

Condition:

PR open

older than 5 days

Alert:

{
   "type":"STALE_PR",

   "message":
   "PR inactive",

   "pr":
   "<title>"
}

---

## Rule 3

Inactive Contributor

Condition:

Contributor exists

No commits

Alert:

{
   "type":
   "INACTIVE_CONTRIBUTOR",

   "developer":
   "<name>"
}

---

## Risk Scoring

LOW:

0 alerts

MEDIUM:

1–2 alerts

HIGH:

3 or more alerts

---

## Expected Output

No risks:

{
   "risk_level":"LOW",

   "alerts":[]
}

Example:

{
   "risk_level":"MEDIUM",

   "alerts":[
      {
         "type":
         "OVERDUE_TASK",

         "task":
         "Fix divide by zero bug"
      }
   ]
}

---

## Testing

Create:

tests/integration/test_risk.py

Verify:

POST /risk

Use:

live GitHub

live Plane

No mocks.

---

## Restrictions

Do NOT implement:

Claude

LLM

LangGraph

ReAct

Chat

Frontend

Memory

Stop after Risk Engine.

# Sprint 2 Day 9 — ReAct + MCP Reasoning

Current status:

Sprint 1

✓ GitHub integration

✓ Plane integration

✓ Merge layer

✓ SprintContext

✓ FastMCP tools

Sprint 2

✓ Day 6 Summary Agent

✓ Day 7 Standup Agent

✓ Day 8 Risk Engine

Current task:

Day 9

ReAct + MCP reasoning engine

---

## Goal

Build an agent that reasons using MCP tools.

Use existing MCP tools:

get_commits()

get_pull_requests()

get_tasks()

get_team_activity()

Do NOT rebuild tools.

Use existing implementation.

No LLM.

Rule-based reasoning only.

---

## Create

agents/

react/

react_agent.py

react_prompt.py

backend/routes/

react_routes.py

tests/integration/

test_react.py

Register route:

backend/app.py

Endpoint:

POST /react

---

## Input

Request:

{
   "question":
   "What is sprint status?"
}

Supported questions:

1.

What is sprint status?

2.

Any risks?

3.

Who worked yesterday?

4.

What tasks remain?

---

## ReAct Flow

Thought

↓

Action

↓

Observation

↓

Answer

Return reasoning trace.

---

## Query Type 1

Question:

What is sprint status?

Action:

get_tasks

get_team_activity

Observation:

Done tasks

In Progress tasks

Todo tasks

Answer example:

Sprint healthy.

1 completed task.

1 task in progress.

4 tasks pending.

---

## Query Type 2

Question:

Any risks?

Action:

Risk engine

Observation:

risk_level

alerts

Answer:

No risks detected.

or

Medium risk due to overdue tasks.

---

## Query Type 3

Question:

Who worked yesterday?

Action:

get_commits

Observation:

contributors

commit messages

Answer:

Developer:

harshavardhaneros

Work:

Added addition operation

Initial calculator project

---

## Query Type 4

Question:

What tasks remain?

Action:

get_tasks

Observation:

Todo tasks

Answer:

Dark theme support

Add calculator history feature

Add multiplication support

Implement addition operation

---

## Output Format

{
   "trace":[

      {
         "thought":
         "Need sprint status"
      },

      {
         "action":
         "get_tasks"
      },

      {
         "observation":
         "1 done, 1 in progress"
      }

   ],

   "answer":
   "Sprint healthy"
}

---

## Testing

Create:

tests/integration/test_react.py

Verify:

POST /react

Use live data.

No mocks.

---

## Restrictions

Do NOT implement:

Claude

LangGraph

Chat API

Frontend

Memory

Stop after ReAct implementation.

# Sprint 2 Day 10 — Local LLM Integration (Ollama + Qwen)

Current status:

Sprint 1

✓ GitHub integration

✓ Plane integration

✓ Merge layer

✓ SprintContext

✓ FastMCP

Sprint 2

✓ Day 6 Summary Agent

✓ Day 7 Standup Agent

✓ Day 8 Risk Engine

✓ Day 9 ReAct + MCP

Current task:

Day 10

Local LLM integration

Use:

Ollama

Qwen

No Claude.

No paid APIs.

---

## Goal

Add AI-generated narratives.

Keep existing rule engines.

LLM improves:

Summary output

Standup explanation

Risk explanation

ReAct answer refinement

Do NOT remove rule logic.

Existing agents remain source of truth.

LLM only enhances responses.

---

## Install

Install Ollama:

:contentReference[oaicite:0]{index=0}

Pull model:

Small:

```bash
ollama pull qwen2.5:7b
```

Recommended:

```bash
ollama pull qwen3:8b
```

Optional:

```bash
ollama pull llama3.1:8b
```

Start:

```bash
ollama serve
```

Verify:

```bash
ollama list
```

---

## Environment

Add:

LLM_PROVIDER=ollama

OLLAMA_MODEL=qwen3:8b

OLLAMA_HOST=http://localhost:11434

Store:

.env

Update:

backend/config.py

---

## Create

integrations/

llm/

__init__.py

llm_client.py

agents/

summary/

llm_summary.py

standup/

llm_standup.py

risk/

llm_risk.py

react/

llm_react.py

tests/integration/

test_llm.py

---

## LLM Client

Implement:

generate_response()

Input:

system_prompt

user_prompt

Return:

text

Provider:

ollama

Model:

configurable

Default:

qwen3:8b

Future support:

claude

gemini

openai

Keep abstraction layer.

---

## Summary Upgrade

Existing:

POST /summary

Add:

mode:

rule

llm

Example:

POST /summary?mode=llm

LLM generates:

narrative

recommendations

health explanation

Keep:

completed_work

pending_tasks

blockers

rule output

---

## Standup Upgrade

POST /standup?mode=llm

Generate:

Yesterday narrative

Today narrative

Blocker explanation

Keep structured output.

---

## Risk Upgrade

POST /risk?mode=llm

Generate:

risk explanation

priority

recommendations

Keep:

risk_level

alerts

---

## ReAct Upgrade

POST /react

Keep:

Thought

Action

Observation

Do NOT remove trace.

LLM only improves:

final answer

summary

recommendations

---

## Testing

Create:

tests/integration/test_llm.py

Verify:

summary mode

standup mode

risk mode

react mode

Skip:

if Ollama unavailable.

Use:

local inference only.

No internet APIs.

---

## Restrictions

Do NOT implement:

LangGraph

Chat

Frontend

Memory

Stop after Local LLM integration.

# Sprint 2 Day 10 — Local LLM Integration (Ollama + Qwen)

Current status:

Sprint 1

✓ GitHub integration

✓ Plane integration

✓ Merge layer

✓ SprintContext

✓ FastMCP

Sprint 2

✓ Day 6 Summary Agent

✓ Day 7 Standup Agent

✓ Day 8 Risk Engine

✓ Day 9 ReAct + MCP

Current task:

Day 10

Local LLM Integration

Use:

Ollama

Qwen

No paid APIs

No Claude

---

## Installed Models

qwen3:8b

qwen2.5:7b

gemma4:2b

Default:

qwen3:8b

---

## Goal

Add AI narratives.

Keep existing rule engines.

LLM enhances:

Summary

Standup

Risk explanation

ReAct answer

Do not remove rule outputs.

Rule engines remain source of truth.

---

## Environment

Add:

LLM_PROVIDER=ollama

OLLAMA_MODEL=qwen3:8b

OLLAMA_HOST=http://localhost:11434

Store:

.env

Update:

backend/config.py

---

## Create

integrations/

llm/

__init__.py

llm_client.py

agents/

summary/

llm_summary.py

standup/

llm_standup.py

risk/

llm_risk.py

react/

llm_react.py

tests/integration/

test_llm.py

---

## LLM Client

Implement:

generate_response()

Input:

system_prompt

user_prompt

Return:

text

Provider abstraction:

ollama

future:

claude

gemini

openai

Implement:

ollama only

---

## Summary Upgrade

POST /summary?mode=llm

Keep:

completed_work

pending_tasks

blockers

Add:

narrative

recommendations

health explanation

Example:

{
   "sprint_health":"GOOD",

   "completed_work":[],

   "recommendations":[
      "Finish pending work"
   ],

   "narrative":
   "Sprint progressing well"
}

---

## Standup Upgrade

POST /standup?mode=llm

Generate:

Yesterday narrative

Today narrative

Blocker explanation

Keep structured output.

---

## Risk Upgrade

POST /risk?mode=llm

Generate:

risk explanation

priority

recommendations

Keep:

risk_level

alerts

---

## ReAct Upgrade

POST /react

Keep:

Thought

Action

Observation

Trace remains rule-based.

LLM improves:

final answer

recommendations

summary

---

## Testing

Create:

tests/integration/test_llm.py

Verify:

summary mode

standup mode

risk mode

react mode

Skip:

if Ollama unavailable

Use:

local inference only

---

## Restrictions

Do NOT implement:

LangGraph

Chat

Frontend

Memory

Stop after Local LLM integration.

# Sprint 3 Day 11 — AI Chat Backend

Project status:

Sprint 1 ✓ COMPLETE

- GitHub integration
- Plane integration
- Unified context
- FastMCP
- Integration tests

Sprint 2 ✓ COMPLETE

- Summary Agent
- Standup Agent
- Risk Engine
- ReAct + MCP
- Ollama + Qwen
- LLM verification

Current task:

Sprint 3 Day 11

AI Chat Backend

---

## Objective

Current system requires users to manually call:

GET /github/test

GET /plane/tasks

GET /context

POST /summary

POST /standup

POST /risk

POST /react

We now create one conversational endpoint:

POST /chat

User asks:

"What is sprint status?"

System decides:

summary

standup

risk

react

Then returns response.

---

## Scope

Implement ONLY:

Sprint 3 Day 11

Do NOT implement:

Frontend

Memory

LangGraph

Demo preparation

Stop after chat backend.

---

## Folder Structure

Create:

agents/

chat/

__init__.py

chat_agent.py

chat_router.py

backend/

routes/

chat_routes.py

tests/

integration/

test_chat.py

scripts/

chat/

run_chat.py

---

## Endpoint

POST /chat

Input:

{
   "message":
   "What is sprint status?"
}

---

## Intent Routing

### Summary

Examples:

What is sprint status?

Show sprint progress

How is sprint going?

Route:

summary agent

Use:

mode=llm

---

### Standup

Examples:

Generate standup

Daily update

What did team do yesterday?

Route:

standup agent

Use:

mode=llm

---

### Risk

Examples:

Any risks?

Show blockers

Sprint issues

Route:

risk engine

Use:

mode=llm

---

### Tasks

Examples:

What tasks remain?

Pending work?

Remaining tasks?

Route:

react agent

---

### Activity

Examples:

Who worked yesterday?

Developer activity

Route:

react agent

---

### Fallback

Unknown questions

Route:

react agent

---

## Output Format

Input:

{
   "message":
   "What is sprint status?"
}

Output:

{
   "intent":
   "summary",

   "response":
   "Sprint healthy",

   "trace":[]
}

Risk example:

{
   "intent":
   "risk",

   "response":
   "Low risk sprint",

   "trace":[]
}

---

## Chat Router Responsibilities

chat_router.py

Detect intent

Return:

summary

standup

risk

react

No business logic.

Only routing.

---

## Chat Agent Responsibilities

chat_agent.py

Execute selected agent

Reuse:

summary

standup

risk

react

Do NOT duplicate logic.

Call existing modules.

Keep:

trace

recommendations

rule outputs

LLM narratives

---

## API Route

backend/routes/chat_routes.py

Create:

POST /chat

Register:

backend/app.py

---

## Tests

Create:

tests/integration/test_chat.py

Verify:

Sprint status query

Risk query

Standup query

Remaining tasks query

Unknown fallback query

Run:

python -m pytest tests/integration/test_chat.py -v

---

## Manual Run

Start backend:

uvicorn backend.app:app --reload

Open:

http://127.0.0.1:8000/docs

Test:

POST /chat

Example:

{
   "message":
   "What is sprint status?"
}

Example:

{
   "message":
   "Any risks?"
}

Example:

{
   "message":
   "Generate standup"
}

Example:

{
   "message":
   "What tasks remain?"
}

---

## Add helper script

scripts/chat/run_chat.py

Purpose:

Manual testing

Example:

python scripts/chat/run_chat.py

Should send:

POST /chat

Print response.

---

## Restrictions

Do NOT implement:

Frontend

Memory

LangGraph

Dashboard

Demo flow

Stop after Sprint 3 Day 11.