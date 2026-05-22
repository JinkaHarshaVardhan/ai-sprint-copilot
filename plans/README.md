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

# Sprint 3 Day 12 — Frontend Chat Interface

Current status:

Sprint 1 ✓ COMPLETE

Sprint 2 ✓ COMPLETE

Sprint 3 Day 11 ✓ COMPLETE

Current task:

Sprint 3 Day 12

Frontend Chat UI

---

## Objective

Current interaction:

Swagger

CLI

POST /chat

Not user friendly.

Build:

Browser UI

↓

Message input

↓

POST /chat

↓

AI response

↓

Trace viewer

---

## Scope

Implement ONLY:

Sprint 3 Day 12

Do NOT implement:

Memory

LangGraph

Dashboard

Demo workflow

Stop after frontend.

---

## Create

frontend/

chat/

index.html

style.css

app.js

Optional:

assets/

logo.png

---

## UI Layout

Header:

AI Sprint Copilot

Status:

Connected

Main area:

Chat history

User message cards

Assistant response cards

Input:

Textbox

Send button

Optional:

Trace panel

Show:

intent

trace

recommendations

---

## Flow

User types:

What is sprint status?

Frontend:

POST

/chat?mode=llm

Backend returns:

summary

LLM narrative

recommendations

trace

Render all.

---

## Supported Queries

Sprint status

Generate standup

Any risks?

What tasks remain?

Who worked yesterday?

Unknown fallback

---

## API Call

Endpoint:

POST /chat

Example:

{
   "message":
   "Any risks?"
}

Use:

mode=llm

URL:

http://127.0.0.1:8000/chat?mode=llm

---

## UI Behavior

Show:

message

response

intent

trace

recommendations

If trace empty:

hide trace panel

If recommendations exist:

render list

If risk:

show alerts

If standup:

show standups

Preserve agent fields.

---

## app.js Responsibilities

Send request

Receive JSON

Render response

Render trace

Render recommendations

No AI logic.

No routing.

No backend changes.

---

## Manual Run

Backend:

uvicorn scripts.backend.app:app --reload

Frontend:

Open:

frontend/chat/index.html

Browser:

Ask:

What is sprint status?

Generate standup

Any risks?

What tasks remain?

---

## Tests

Create:

tests/frontend/

test_ui.md

Verify:

Chat renders

Response visible

Trace visible

Recommendations visible

Risk alerts visible

Standup visible

Fallback visible

---

## Restrictions

Do NOT implement:

Memory

LangGraph

Dashboard

Demo

Stop after Sprint 3 Day 12.

# Sprint 3 Day 13 — Conversation Memory

Status:

Sprint 3 Day 12 ✓ COMPLETE

Current task:

Sprint 3 Day 13

Memory Layer

---

## Objective

Current system is stateless.

Every query is isolated.

Need:

Remember previous messages

Store conversation context

Support follow-up queries

---

## Create

memory/

session_memory.py

memory_manager.py

backend/

routes/

memory_routes.py

tests/

integration/

test_memory.py

scripts/

memory/

run_memory.py

---

## Features

Store:

message

intent

response

timestamp

conversation history

Keep:

Last 10 messages

FIFO removal

---

## Memory API

POST /memory

Input:

{
   "message":
   "What is sprint status?"
}

GET /memory/history

Returns:

[
   {
      "message":
      "What is sprint status?"
   },
   {
      "message":
      "Any risks?"
   }
]

DELETE /memory/clear

Clears session.

---

## Chat Integration

POST /chat

Before:

Only current query

After:

Current query

+

Previous memory

Examples:

User:

What is sprint status?

User:

continue

User:

show risks too

System understands.

---

## Verification

Test:

status

follow-up

history

clear memory

overflow >10

Run:

python -m pytest tests/integration/test_memory.py -v

---

## Restrictions

No LangGraph

No dashboard

No demo

Stop after Day 13

# Sprint 3 Day 14 — LangGraph Orchestration

Status:

Sprint 3 Day 13 ✓ COMPLETE

Current task:

Sprint 3 Day 14

LangGraph Workflow Layer

---

## Objective

Current flow:

User

↓

Chat

↓

Intent Router

↓

Summary OR Risk OR Standup OR ReAct

↓

LLM

↓

Response

Agents run independently.

Need orchestration.

New flow:

User

↓

Memory

↓

Intent

↓

LangGraph

↓

Summary

Risk

Standup

ReAct

↓

LLM

↓

Response

---

## Create

workflow/

langgraph/

__init__.py

graph_builder.py

nodes.py

state.py

router.py

scripts/

workflow/

run_graph.py

tests/

integration/

test_langgraph.py

---

## State Model

Create state:

message

intent

history

context

agent_output

trace

response

Example:

{
   "message":
   "What is sprint status?",

   "intent":
   "summary",

   "history":[...],

   "trace":[...]
}

---

## Nodes

Memory Node

Load history

Intent Node

Detect route

Summary Node

Call summary agent

Standup Node

Call standup

Risk Node

Call risk engine

ReAct Node

Call react

LLM Node

Refine answer

Output Node

Return final result

---

## Router Rules

status

→ summary

standup

→ standup

risk

→ risk

tasks

→ react

activity

→ react

fallback

→ react

---

## Graph Flow

START

↓

Memory

↓

Intent

↓

Agent

↓

LLM

↓

END

Support:

Summary path

Risk path

Standup path

ReAct path

---

## Chat Integration

POST /chat

Before:

direct agent call

After:

LangGraph execution

Chat uses graph.

No direct routing.

---

## CLI

Create:

scripts/workflow/run_graph.py

Example:

python scripts/workflow/run_graph.py

Input:

What is sprint status?

Output:

graph state

trace

response

---

## Tests

Create:

tests/integration/test_langgraph.py

Verify:

summary path

risk path

standup path

react path

memory path

Run:

python -m pytest tests/integration/test_langgraph.py -v

---

## Verification

Open UI:

frontend/chat/index.html

Ask:

What is sprint status?

Any risks?

Generate standup

Who worked yesterday?

Verify:

graph executes

trace exists

memory preserved

LLM works

---

## Restrictions

No dashboard

No demo

Stop after Sprint 3 Day 14

# Sprint 3 Day 15 — Multi-Agent Merge + Final Demo Layer

Status:

Sprint 3 Day 14 ✓ COMPLETE

Current task:

Sprint 3 Day 15

Multi-agent execution

LangChain integration

Final orchestration

Demo preparation

---

## Objective

Current system:

Single intent

↓

Single agent

↓

LLM

Need:

Multiple agents

↓

Parallel execution

↓

Merge

↓

LLM refinement

↓

Unified response

---

## Create

workflow/

merge/

merge_manager.py

parallel_executor.py

response_builder.py

langchain/

__init__.py

prompts.py

chains.py

parsers.py

runnables.py

scripts/

demo/

run_demo.py

tests/

integration/

test_merge.py

test_demo.py

---

## Add LangChain

Use:

PromptTemplate

RunnableSequence

RunnableParallel

StrOutputParser

Do NOT replace LangGraph.

LangGraph stays as orchestrator.

LangChain becomes execution layer.

---

## New Flow

User:

What is sprint status and risks?

↓

Memory

↓

Intent split

summary

risk

↓

Parallel execution

Summary node

Risk node

↓

Merge manager

↓

LangChain prompt

↓

Qwen

↓

Final answer

---

## Supported Multi-Agent Queries

Examples:

What is sprint status and risks?

Generate standup and remaining tasks

Show risks and team activity

Status plus blockers

Summary + standup + risk

Unknown

↓

ReAct fallback

---

## Merge Manager

Responsibilities:

Collect outputs

Merge traces

Merge recommendations

Merge narratives

Return unified state

Example:

{
   "summary": {...},

   "risk": {...},

   "standup": {...}
}

↓

Merged response

---

## LangChain Layer

prompts.py

Prompt templates

chains.py

RunnableSequence

runnables.py

Parallel execution

parsers.py

Structured output parser

No direct API logic.

No memory logic.

---

## Chat Integration

POST /chat

Before:

Single path

After:

Multi-path

Example:

status + risks

↓

summary node

risk node

↓

merge

↓

LLM

↓

response

---

## Demo CLI

Create:

scripts/demo/run_demo.py

Examples:

python scripts/demo/run_demo.py

Question:

What is sprint status and risks?

Output:

merged graph

trace

response

---

## Tests

Create:

tests/integration/test_merge.py

tests/integration/test_demo.py

Verify:

summary+risk

summary+standup

risk+react

full merge

fallback

Run:

python -m pytest tests/integration/test_merge.py -v

python -m pytest tests/integration/test_demo.py -v

---

## Demo Verification

Frontend:

frontend/chat/index.html

Ask:

What is sprint status and risks?

Generate standup and remaining tasks

Show blockers and activity

Verify:

parallel execution

merged response

trace

recommendations

memory preserved

LLM output

---

## Final Architecture

GitHub

+

Plane

↓

Context

↓

FastMCP

↓

Memory

↓

LangGraph

↓

Parallel agents

↓

LangChain

↓

Qwen

↓

Frontend

---

## Restrictions

Do NOT add:

Dashboard analytics

RAG

Vector DB

Slack bot

Meeting summarizer

Stop after Sprint 3 Day 15.

# Sprint 3 Day 15 — Merge Bug Fix Patch

Status:

Sprint 3 Day 15 ✓ IMPLEMENTED

Current task:

Sprint 3 Day 15 Patch

Fix multi-agent merge routing issues

---

## Objective

Day 15 merge layer works:

✓ LangGraph

✓ LangChain

✓ Parallel execution

✓ Summary + Risk

✓ Summary + Standup

But two merge cases fail.

Need patch only.

Do NOT redesign architecture.

Do NOT touch memory.

Do NOT touch frontend.

Only fix merge routing.

---

# Bug 1

Query:

Generate standup and remaining tasks

Current:

standup

+

risk

Observed output:

No risks detected

Expected:

standup

+

react(task mode)

Expected result:

Standup output

+

Remaining tasks

Example:

Implement addition operation

Dark theme support

etc.

Required mapping:

remaining tasks

pending tasks

tasks remain

remaining work

todo work

↓

react(task mode)

NOT

risk

---

# Bug 2

Query:

Status plus blockers

Current:

risk only

Expected:

summary

+

risk

Required mapping:

status

↓

summary

blockers

↓

risk

↓

merge

Expected:

{
   "intent":"merge",

   "intents":[
      "summary",
      "risk"
   ]
}

---

## Files To Update

workflow/

merge/

intent_splitter.py

Possible updates:

merge_manager.py

parallel_executor.py

ONLY IF REQUIRED

Do NOT modify:

LangGraph

Memory

Frontend

Qwen integration

Chat UI

---

## Intent Rules

Summary keywords:

status

progress

sprint

health

Standup keywords:

standup

daily update

yesterday work

Risk keywords:

risk

blockers

issues

delays

React-task keywords:

remaining tasks

pending work

todo

tasks remain

remaining work

activity

team activity

---

## Tests

Update:

tests/

integration/

test_merge.py

Add:

test_standup_and_tasks()

Verify:

Generate standup and remaining tasks

Expected:

standup

+

react

Add:

test_status_and_blockers()

Verify:

Status plus blockers

Expected:

summary

+

risk

Run:

python -m pytest tests/integration/test_merge.py -v

All tests must pass.

---

## Verification

Run:

python scripts/demo/run_demo.py "Generate standup and remaining tasks"

Expected:

{
   "intents":[
      "standup",
      "react"
   ]
}

Run:

python scripts/demo/run_demo.py "Status plus blockers"

Expected:

{
   "intents":[
      "summary",
      "risk"
   ]
}

Verify:

merged response

parallel=true

agent_count=2

recommendations merged

trace merged

---

## Restrictions

No new features

No RAG

No Vector DB

No dashboard

No Slack

No meeting summarizer

Stop after bug fix.

# Sprint 4 — A2A Runtime Upgrade

Goal:

Convert AI Sprint Copilot into:

AI Sprint Copilot A2A Edition

Showcase:

✓ Agent2Agent Protocol

✓ LangGraph orchestration

✓ LangChain refinement

✓ Multi-agent execution

✓ Agent observability

✓ Real-time agent routing panel

---

## Target Architecture

User

↓

Chat UI

↓

Router Agent (A2A Client)

↓

Agent Discovery

GET /.well-known/agent-card.json

↓

LangGraph Supervisor

├── Summary Agent
├── Standup Agent
├── Risk Agent
├── ReAct Agent
├── Memory Agent
├── GitHub Agent
├── Plane Agent
├── Merge Agent

↓

LangChain Merge

↓

Qwen (Ollama)

↓

UI Response

---

## A2A Components

Create:

a2a/

cards/

summary_card.json

risk_card.json

standup_card.json

react_card.json

memory_card.json

github_card.json

plane_card.json

merge_card.json

router_card.json

---

## A2A Runtime

Create:

a2a/

core/

message.py

task.py

artifact.py

part.py

context.py

events.py

agent_registry.py

a2a_client.py

a2a_server.py

stream_manager.py

task_manager.py

---

## Agent Discovery

Expose:

GET

/.well-known/agent-card.json

Each agent must expose:

name

skills

endpoint

input_modes

output_modes

streaming=true

---

## LangGraph

Keep existing graph.

Upgrade nodes:

Memory Node

↓

Router Node

↓

A2A SendMessage

↓

Agent Execute

↓

Task Update

↓

Artifact Update

↓

LangChain Merge

↓

Output Node

---

## LangChain Layer

Use:

PromptTemplate

RunnableSequence

RunnableParallel

MergeOutputParser

Add:

A2A response formatter

artifact parser

trace formatter

---

## UI Upgrade

Add RIGHT PANEL:

Agent Observatory

Sections:

1.

Agent Cards

online

busy

idle

2.

Active Agent Flow

Router

↓

Risk

↓

Summary

↓

Merge

3.

A2A Logs

09:41

Router → SendMessage

09:41

Risk → WORKING

09:42

ArtifactUpdate

09:42

Completed

4.

Task Viewer

task_id

context_id

status

artifact_id

5.

LangGraph Trace

node path

conditional edge

parallel fanout

6.

LangChain Trace

prompt

runnable

parser

merge

---

## Multi-Agent Queries

“What is sprint status and risks?”

Router

↓

Summary Agent

+

Risk Agent

↓

Merge Agent

↓

LangChain

↓

Response

“Generate standup and remaining tasks”

Standup

+

ReAct

↓

Merge

---

## Verification

python scripts/demo/run_demo.py

"What is sprint status and risks?"

Expected:

summary

risk

merge

task ids

artifacts

A2A logs

Open:

frontend/chat

Verify:

right observability panel

agent cards

streaming logs

LangGraph view

LangChain view

---

Do NOT remove:

existing agents

memory

merge

tests

Ollama

Only wrap into A2A.

# Sprint 4.1 — Dynamic Project Tracking

Goal:

Make AI Sprint Copilot reusable across projects.

Users only edit:

.env

No code changes needed.

---

## Environment Variables

Create:

.env

```env

# Github

GITHUB_TOKEN=

GITHUB_REPOS=org/repo1,org/repo2

GITHUB_BRANCH=main

SYNC_GITHUB=true

# Plane

PLANE_API_KEY=

PLANE_WORKSPACE_ID=

PLANE_PROJECT_UUID=

SYNC_PLANE=true

# Runtime

PROJECT_NAME=

PROJECT_DOMAIN=

AUTO_DISCOVERY=true

REFRESH_INTERVAL_MIN=15

# LLM

OLLAMA_MODEL=qwen3

```

---

## Dynamic Sources

System automatically tracks:

Github:

repositories

commits

PRs

issues

contributors

branches

release tags

Plane:

epics

tasks

sprints

assignees

blockers

status

priority

labels

---

## New Runtime Layer

backend/

config/

project_loader.py

env_parser.py

source_registry.py

project_memory.py

dynamic_router.py

---

## Flow

Startup

↓

Read .env

↓

Load repos

↓

Load Plane UUID

↓

Create ProjectContext

↓

Register memory

↓

Update Agent Cards

↓

LangGraph routing

↓

Ready

---

## Project Context

Example:

```python

ProjectContext(

name="AI Sprint Copilot",

repos=[

"harsha/ai-sprint",

"harsha/frontend"

],

plane_uuid="xyz123",

workspace="team"

)

```

All agents receive:

project_context

repo list

plane ids

task cache

memory cache

---

## Auto Detection

Changing:

GITHUB_REPOS

or

PLANE_PROJECT_UUID

Triggers:

refresh agents

rebuild cache

reload memory

reload graph

update UI

No restart required.

---

## Agent Upgrade

Github Agent:

read active repos

track commits

track PRs

track branches

Plane Agent:

read active project uuid

load sprint

load blockers

load velocity

Summary Agent:

consume github + plane

Risk Agent:

consume sprint state

Merge Agent:

combine outputs

Router Agent:

route by project

---

## UI Additions

Right Panel:

ACTIVE PROJECT

Name

Repo Count

Plane UUID

Workspace

SYNC STATUS

Github synced

Plane synced

MEMORY STATUS

Loaded

Refreshing

Failed

Tracked Repos

repo1

repo2

repo3

Project Switch Event Log

repo changed

plane updated

memory rebuilt

---

## Runtime Commands

Initial:

python scripts/load_project.py

Refresh:

python scripts/refresh_context.py

Verify:

python scripts/check_sources.py

Expected:

repos discovered

plane loaded

memory updated

agents refreshed

---

## Tests

tests/

test_env_loader.py

test_repo_refresh.py

test_plane_switch.py

test_context_reload.py

test_memory_refresh.py


# Sprint 4.2

AI Sprint Copilot A2A + GraphRAG Edition

Goal:

Keep:

✓ A2A

✓ LangGraph

✓ LangChain

✓ Memory

✓ Existing agents

Add:

✓ GraphRAG

✓ Knowledge graph

✓ Entity extraction

✓ Relationship retrieval

✓ Community summaries

✓ Graph observability UI

---

## Architecture

Github

Plane

Memory

Chat History

↓

Graph Builder

Entity Extraction

↓

Relationship Extraction

↓

Knowledge Graph

↓

Community Detection

↓

Summary Generation

↓

Graph Store

↓

A2A Runtime

↓

LangGraph Supervisor

↓

Agents

Summary

Standup

Risk

ReAct

Memory

Merge

Graph Agent

↓

LangChain Merge

↓

Qwen

---

## Graph Entities

Developer

Task

Repo

Commit

PR

Sprint

Issue

Risk

Feature

Epic

Branch

Community

---

## Relations

developer

WORKS_ON

task

task

BLOCKED_BY

risk

commit

BELONGS_TO

repo

pr

REVIEWS

developer

task

LINKED_TO

commit

feature

PART_OF

epic

sprint

CONTAINS

task

---

## Graph Layer

Create:

graphrag/

builder/

entity_extractor.py

relation_extractor.py

graph_builder.py

community_detector.py

summary_generator.py

embedding_manager.py

graph_store.py

query_router.py

---

## Retrieval Modes

1.

LOCAL

Entity lookup

Example:

Who owns calculator history feature?

↓

task

↓

developer

↓

answer

---

2.

GLOBAL

Community search

Example:

Major sprint themes?

↓

Backend

UI

Risk

Testing

---

3.

DRIFT

Local + Global

Example:

How is Harsha related to overdue work?

developer

↓

tasks

↓

risk

↓

community

---

4.

BASIC

Current RAG

---

## Graph Agent

New agent:

GraphAgent

Responsibilities:

build graph

query graph

community search

graph traversal

neighbor retrieval

multi-hop reasoning

---

## LangGraph Update

Memory

↓

Router

↓

Graph Node

↓

A2A SendMessage

↓

Agent Execution

↓

Merge

↓

Output

Graph node injects:

entities

relations

communities

paths

---

## LangChain Upgrade

Add:

GraphPromptTemplate

GraphRunnable

CommunityParser

PathParser

MergeGraphOutput

---

## UI

Right Panel

Existing:

Agent Flow

A2A Logs

Task Viewer

LangGraph Trace

LangChain Trace

Add:

GRAPHRAG TAB

Sections:

1.

Entities

Developer

Task

Repo

PR

Risk

2.

Relations

Harsha

WORKS_ON

Calculator History

Calculator History

BLOCKED_BY

Review Delay

3.

Communities

Backend

Frontend

Risk

Research

4.

Graph Traversal

Developer

↓

Task

↓

Risk

↓

Sprint

5.

Retrieval Mode

LOCAL

GLOBAL

DRIFT

BASIC

6.

Graph Path Viewer

developer

→ task

→ commit

→ repo

7.

Community Summary

Current sprint focused on:

backend features

pending tasks

review delays

---

## Runtime

Build graph:

python scripts/graphrag/build_graph.py

Inspect:

python scripts/graphrag/show_graph.py

Query:

python scripts/graphrag/query_graph.py

"What risks affect calculator tasks?"

Mode:

local

global

drift

---

## Tests

tests/graphrag/

test_entities.py

test_relations.py

test_communities.py

test_local_search.py

test_global_search.py

test_drift_search.py

test_graph_agent.py
