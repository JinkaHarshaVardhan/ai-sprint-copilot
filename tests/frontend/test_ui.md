# Frontend Chat UI — Manual Verification Checklist

Sprint 3 Day 12 — `frontend/chat/`

## Prerequisites

- [ ] Backend running: `uvicorn scripts.backend.app:app --reload`
- [ ] Backend reachable: http://127.0.0.1:8000/ returns JSON
- [ ] Ollama running (for `mode=llm` responses): `ollama serve`
- [ ] `.env` configured (GitHub + Plane) for live agent data
- [ ] Static file server for frontend (required — do not open `index.html` as `file://`):

```powershell
cd D:\AI_scrum_master\ai-sprint-copilot\frontend
python -m http.server 5500
```

- [ ] Open UI: http://127.0.0.1:5500/chat/index.html

## Layout

- [ ] Header shows **AI Sprint Copilot**
- [ ] Status indicator shows **Connected** when backend is up
- [ ] Status shows **Disconnected** when backend is stopped
- [ ] Chat history area visible
- [ ] Message input and **Send** button visible
- [ ] Side panel placeholder text visible before first message
- [ ] Welcome card shows suggested prompts

## Interaction

- [ ] Clicking a prompt chip fills the input box
- [ ] Enter sends message (Shift+Enter adds newline)
- [ ] Send button shows loading state while waiting
- [ ] User message appears as a right-aligned bubble
- [ ] Assistant message appears as a left-aligned bubble
- [ ] Welcome card disappears after first message

## Sprint status query

Send: `What is sprint status?`

- [ ] Request succeeds (no CORS / network error)
- [ ] `intent` badge shows **summary**
- [ ] `response` text is visible in chat
- [ ] Narrative or health fields visible when returned
- [ ] Recommendations panel appears if recommendations returned
- [ ] Trace panel stays hidden when trace is empty

## Standup query

Send: `Generate standup`

- [ ] `intent` badge shows **standup**
- [ ] `response` text visible
- [ ] Standups panel shows developer cards (yesterday / today / blockers)
- [ ] Recommendations panel visible when present

## Risk query

Send: `Any risks?`

- [ ] `intent` badge shows **risk**
- [ ] `response` text visible
- [ ] Risk alerts panel shows risk level and alerts (or “No alerts”)
- [ ] Recommendations panel visible when present

## Tasks query

Send: `What tasks remain?`

- [ ] `intent` badge shows **react**
- [ ] `response` lists remaining tasks or “No remaining tasks”
- [ ] Trace panel shows ReAct steps (thought / action / observation)
- [ ] Recommendations panel visible when present

## Activity query

Send: `Who worked yesterday?`

- [ ] `intent` badge shows **react**
- [ ] `response` mentions developers / commits
- [ ] Trace panel shows `get_commits` action

## Fallback query

Send: `Tell me about quantum physics`

- [ ] `intent` badge shows **react**
- [ ] `response` shows fallback help text (sprint status, risks, etc.)
- [ ] Trace panel may show “Question not recognized” thought

## Error handling

- [ ] Stop backend → status shows **Disconnected**
- [ ] Send message with backend down → error bubble in chat (no crash)
- [ ] Restart backend → status returns to **Connected** after refresh

## API contract

- [ ] Browser calls `POST http://127.0.0.1:8000/chat?mode=llm`
- [ ] Request body: `{ "message": "..." }`
- [ ] Response includes at minimum: `intent`, `response`, `trace`

## Out of scope (Day 12)

- [ ] Not testing memory persistence
- [ ] Not testing LangGraph
- [ ] Not testing dashboard / demo flow

---

**Pass criteria:** All checked items for the five query types (status, standup, risk, tasks, fallback) plus layout and interaction.
