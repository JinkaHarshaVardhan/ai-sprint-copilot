const API_BASE = "http://127.0.0.1:8000";
const CHAT_MODE = new URLSearchParams(window.location.search).get("mode") || "llm";
const CHAT_URL = `${API_BASE}/chat?mode=${encodeURIComponent(CHAT_MODE)}`;
const CHAT_TIMEOUT_MS = 300000;
const FRONTEND_URL = "http://127.0.0.1:5500/chat/index.html";

const chatHistory = document.getElementById("chat-history");
const welcomeCard = document.getElementById("welcome-card");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendBtn = document.getElementById("send-btn");
const statusDot = document.getElementById("status-dot");
const statusLabel = document.getElementById("status-label");

const tracePanel = document.getElementById("trace-panel");
const traceContent = document.getElementById("trace-content");
const recommendationsPanel = document.getElementById("recommendations-panel");
const recommendationsContent = document.getElementById("recommendations-content");
const alertsPanel = document.getElementById("alerts-panel");
const alertsContent = document.getElementById("alerts-content");
const standupsPanel = document.getElementById("standups-panel");
const standupsContent = document.getElementById("standups-content");
const panelEmpty = document.getElementById("panel-empty");

const agentCardsEl = document.getElementById("agent-cards");
const activeFlowEl = document.getElementById("active-flow");
const a2aLogsEl = document.getElementById("a2a-logs");
const taskViewerEl = document.getElementById("task-viewer");
const langgraphTraceEl = document.getElementById("langgraph-trace");
const langchainTraceEl = document.getElementById("langchain-trace");
const obsEmpty = document.getElementById("obs-empty");
const projectContent = document.getElementById("project-content");

let isSending = false;

let backendConnected = false;

let projectPollTimer = null;

document.addEventListener("DOMContentLoaded", () => {
  checkBackendStatus();
  bindEvents();
  bindObservatoryTabs();
  startProjectPolling();
});

function bindEvents() {
  chatForm.addEventListener("submit", onSubmit);

  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      chatForm.requestSubmit();
    }
  });

  document.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      messageInput.value = chip.dataset.prompt || "";
      messageInput.focus();
    });
  });
}

async function checkBackendStatus() {
  try {
    const response = await fetch(`${API_BASE}/`, {
      method: "GET",
      signal: AbortSignal.timeout(5000),
    });

    if (response.ok) {
      setConnectionStatus(true);
      await Promise.all([preloadAgentCards(), loadActiveProject()]);
      return;
    }

    setConnectionStatus(false);
  } catch {
    setConnectionStatus(false);
  }
}

async function preloadAgentCards() {
  try {
    const response = await fetch(`${API_BASE}/a2a/agents`, {
      signal: AbortSignal.timeout(5000),
    });

    if (!response.ok) {
      return;
    }

    const data = await response.json();
    const cards = (data.agents || []).map((card) => ({
      agentId: card.agentId,
      name: card.name,
      status: card.status || "online",
      skills: card.skills || [],
    }));

    if (cards.length) {
      obsEmpty.hidden = true;
      agentCardsEl.innerHTML = renderAgentCards(cards);
    }
  } catch {
    /* backend may have gone away; ignore */
  }
}

function setConnectionStatus(connected) {
  backendConnected = connected;
  statusDot.classList.toggle("connected", connected);
  statusDot.classList.toggle("disconnected", !connected);
  statusLabel.textContent = connected ? "Connected" : "Disconnected";

  const banner = document.getElementById("connection-banner");
  if (banner) {
    banner.hidden = connected;
  }

  sendBtn.disabled = isSending || !connected;
}

function backendSetupHint() {
  return (
    "Start the backend in a separate terminal:\n" +
    "  cd ai-sprint-copilot\n" +
    "  uvicorn scripts.backend.app:app --reload\n\n" +
    `Open this UI at ${FRONTEND_URL} (not as a local file).\n` +
    "From the frontend folder:\n" +
    "  python -m http.server 5500"
  );
}

async function onSubmit(event) {
  event.preventDefault();

  const message = messageInput.value.trim();

  if (!message || isSending) {
    return;
  }

  if (!backendConnected) {
    await checkBackendStatus();
    if (!backendConnected) {
      appendErrorMessage(backendSetupHint());
      return;
    }
  }

  hideWelcome();
  appendUserMessage(message);
  messageInput.value = "";
  setLoading(true);

  try {
    const data = await sendChatRequest(message);
    appendAssistantMessage(data);
    renderSidePanels(data);
    renderObservatory(data);
    renderGraphRAG(data);
    if (data.project) {
      renderProjectPanel({ project: data.project });
    } else {
      loadActiveProject();
    }
    setConnectionStatus(true);
  } catch (error) {
    let message = error.message || "Request failed.";

    if (
      message.includes("Failed to fetch") ||
      message.includes("aborted") ||
      error.name === "TimeoutError"
    ) {
      message = backendSetupHint();
    }

    appendErrorMessage(message);
    setConnectionStatus(false);
  } finally {
    setLoading(false);
  }
}

async function sendChatRequest(message) {
  const response = await fetch(CHAT_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ message }),
    signal: AbortSignal.timeout(CHAT_TIMEOUT_MS),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(
      `API error ${response.status}: ${detail || response.statusText}`
    );
  }

  return response.json();
}

function hideWelcome() {
  if (welcomeCard) {
    welcomeCard.remove();
  }
}

function appendUserMessage(text) {
  const el = createMessageElement("user", text);
  chatHistory.appendChild(el);
  scrollToBottom();
}

function appendAssistantMessage(data) {
  const wrapper = document.createElement("div");
  wrapper.className = "message assistant";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";

  if (data.intent) {
    const badge = document.createElement("span");
    const intentClass =
      data.intent === "merge" ? "intent-merge" : `intent-${escapeAttr(data.intent)}`;
    badge.className = `intent-badge ${intentClass}`;
    badge.textContent = data.merged ? `${data.intent} (multi)` : data.intent;
    bubble.appendChild(badge);
    bubble.appendChild(document.createElement("br"));
  }

  const responseText = document.createElement("div");
  responseText.textContent = data.response || "(no response)";
  bubble.appendChild(responseText);

  const extra = buildAssistantExtra(data);
  if (extra) {
    bubble.appendChild(extra);
  }

  wrapper.appendChild(bubble);

  const meta = document.createElement("div");
  meta.className = "message-meta";
  meta.textContent = formatTime(new Date());
  wrapper.appendChild(meta);

  chatHistory.appendChild(wrapper);
  scrollToBottom();
}

function buildAssistantExtra(data) {
  const parts = [];

  if (data.narrative && data.narrative !== data.response) {
    parts.push(`Narrative: ${data.narrative}`);
  }

  if (data.sprint_health) {
    parts.push(`Health: ${data.sprint_health}`);
  }

  if (data.risk_level) {
    parts.push(`Risk level: ${data.risk_level}`);
  }

  if (!parts.length) {
    return null;
  }

  const el = document.createElement("div");
  el.className = "assistant-extra";
  el.innerHTML = parts
    .map((part) => {
      const [label, ...rest] = part.split(": ");
      return `<strong>${escapeHtml(label)}:</strong> ${escapeHtml(rest.join(": "))}`;
    })
    .join("<br>");

  return el;
}

function appendErrorMessage(text) {
  const wrapper = document.createElement("div");
  wrapper.className = "message assistant error";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  wrapper.appendChild(bubble);
  chatHistory.appendChild(wrapper);
  scrollToBottom();
}

function renderSidePanels(data) {
  resetSidePanels();

  let anyVisible = false;

  if (data.trace && data.trace.length > 0) {
    traceContent.innerHTML = renderTrace(data.trace);
    tracePanel.hidden = false;
    anyVisible = true;
  }

  if (hasRecommendations(data.recommendations)) {
    recommendationsContent.innerHTML = renderRecommendations(
      data.recommendations
    );
    recommendationsPanel.hidden = false;
    anyVisible = true;
  }

  if (data.intent === "risk" && (data.alerts?.length || data.risk_level)) {
    alertsContent.innerHTML = renderAlerts(data);
    alertsPanel.hidden = false;
    anyVisible = true;
  }

  if (data.standups && data.standups.length > 0) {
    standupsContent.innerHTML = renderStandups(data.standups);
    standupsPanel.hidden = false;
    anyVisible = true;
  }

  panelEmpty.hidden = anyVisible;
}

function startProjectPolling() {
  if (projectPollTimer) {
    clearInterval(projectPollTimer);
  }

  projectPollTimer = setInterval(() => {
    if (backendConnected) {
      loadActiveProject();
    }
  }, 15000);
}

async function loadActiveProject() {
  try {
    const response = await fetch(`${API_BASE}/project`, {
      signal: AbortSignal.timeout(5000),
    });

    if (!response.ok) {
      return;
    }

    const data = await response.json();

    renderProjectPanel(data);
  } catch {
    /* ignore */
  }
}

function renderProjectPanel(data) {
  if (!projectContent) {
    return;
  }

  const project = data.project || data;

  const repos = project.repos || [];

  const sync = project.sync_state || {};

  const events = data.events || sync.events || [];

  projectContent.innerHTML = `
    <div class="project-row"><strong>${escapeHtml(project.name || "—")}</strong></div>
    <div class="project-row">Repos: ${repos.length}</div>
    <ul class="panel-list project-repos">${repos
      .map((r) => `<li>${escapeHtml(r)}</li>`)
      .join("") || "<li><em>None</em></li>"}</ul>
    <div class="project-row">Plane UUID: <code>${escapeHtml((project.plane_uuid || "").slice(0, 18))}…</code></div>
    <div class="project-row">Workspace: ${escapeHtml(project.workspace || "—")}</div>
    <div class="project-row">GitHub sync: ${escapeHtml(sync.github || project.sync_github ? "enabled" : "disabled")}</div>
    <div class="project-row">Plane sync: ${escapeHtml(sync.plane || project.sync_plane ? "enabled" : "disabled")}</div>
    <div class="project-row">Last refresh: ${escapeHtml(data.last_refresh || sync.last_refresh || "—")}</div>
    <div class="project-events">${renderProjectEvents(events)}</div>
  `;
}

function renderProjectEvents(events) {
  if (!events || !events.length) {
    return "<p class='obs-muted'>No project events yet</p>";
  }

  return `<ul class="panel-list">${events
    .slice(-6)
    .reverse()
    .map(
      (e) =>
        `<li><span class="event-type">${escapeHtml(e.type)}</span> ${escapeHtml(e.detail || "")}</li>`
    )
    .join("")}</ul>`;
}

function bindObservatoryTabs() {
  document.querySelectorAll(".obs-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.tab;

      document.querySelectorAll(".obs-tab").forEach((t) => {
        t.classList.toggle("active", t.dataset.tab === target);
      });

      document.getElementById("obs-tab-a2a").hidden = target !== "a2a";
      document.getElementById("obs-tab-a2a").classList.toggle(
        "active",
        target === "a2a"
      );

      const grPanel = document.getElementById("obs-tab-graphrag");
      grPanel.hidden = target !== "graphrag";
      grPanel.classList.toggle("active", target === "graphrag");
    });
  });
}

function renderGraphRAG(data) {
  const gr = data.graphrag || data.graph_context;

  const grEmpty = document.getElementById("gr-empty");

  if (!gr) {
    if (grEmpty) grEmpty.hidden = false;
    return;
  }

  if (grEmpty) grEmpty.hidden = true;

  const entitiesEl = document.getElementById("gr-entities");
  const relationsEl = document.getElementById("gr-relations");
  const communitiesEl = document.getElementById("gr-communities");
  const traversalEl = document.getElementById("gr-traversal");
  const modeEl = document.getElementById("gr-mode");
  const pathsEl = document.getElementById("gr-paths");
  const summaryEl = document.getElementById("gr-summary");

  const entities = gr.entities || [];

  entitiesEl.innerHTML =
    entities.length > 0
      ? `<ul class="panel-list">${entities
          .map(
            (e) =>
              `<li><strong>${escapeHtml(e.type || "")}</strong> ${escapeHtml(e.name || e.id || "")}</li>`
          )
          .join("")}</ul>`
      : "<p class='obs-muted'>—</p>";

  const relations = gr.relations || [];

  relationsEl.innerHTML =
    relations.length > 0
      ? relations
          .map((r) => {
            const src = r.source_name || r.source || "?";
            const tgt = r.target_name || r.target || "?";
            return `<div class="gr-relation"><span>${escapeHtml(src)}</span> <em>${escapeHtml(r.relation || "")}</em> <span>${escapeHtml(tgt)}</span></div>`;
          })
          .join("")
      : "<p class='obs-muted'>—</p>";

  const communities = gr.communities || [];

  communitiesEl.innerHTML =
    communities.length > 0
      ? `<ul class="panel-list">${communities
          .map(
            (c) =>
              `<li><strong>${escapeHtml(c.label || c.id || "")}</strong> (${(c.members || []).length} members)</li>`
          )
          .join("")}</ul>`
      : "<p class='obs-muted'>—</p>";

  const traversal = gr.traversal || [];

  if (traversal.length) {
    traversalEl.innerHTML = traversal
      .map((step, i) => {
        const entity = step.entity || step;
        const name = entity.name || entity.id || "?";
        const arrow = i < traversal.length - 1 ? '<span class="tr-arrow">↓</span>' : "";
        return `<div class="tr-step">${escapeHtml(name)}${arrow}</div>`;
      })
      .join("");
  } else if ((gr.paths || []).length) {
    traversalEl.innerHTML = gr.paths
      .map((p) => `<div class="tr-step">${escapeHtml(p)}</div>`)
      .join("");
  } else {
    traversalEl.innerHTML = "<p class='obs-muted'>Developer → Task → Risk → Sprint</p>";
  }

  modeEl.innerHTML = `<span class="gr-mode-badge">${escapeHtml((gr.graph_mode || gr.mode || "local").toUpperCase())}</span>`;

  const paths = gr.paths || [];

  pathsEl.innerHTML =
    paths.length > 0
      ? paths.map((p) => `<div class="gr-path">${escapeHtml(p)}</div>`).join("")
      : "<p class='obs-muted'>—</p>";

  summaryEl.innerHTML = `<p>${escapeHtml(gr.community_summary || gr.graph_response || "—")}</p>`;
}

function renderObservatory(data) {
  const a2a = data.a2a;

  if (!a2a) {
    resetObservatory();
    return;
  }

  obsEmpty.hidden = true;

  agentCardsEl.innerHTML = renderAgentCards(a2a.agent_cards || []);
  activeFlowEl.innerHTML = renderFlowList(a2a.flow || []);
  a2aLogsEl.innerHTML = renderA2ALogs(a2a.logs || []);
  taskViewerEl.innerHTML = renderTaskViewer(a2a.tasks || []);
  langgraphTraceEl.innerHTML = renderTraceList(a2a.langgraph_trace || []);
  langchainTraceEl.innerHTML = renderTraceList(a2a.langchain_trace || []);
}

function resetObservatory() {
  agentCardsEl.innerHTML = "";
  activeFlowEl.innerHTML = "";
  a2aLogsEl.innerHTML = "";
  taskViewerEl.innerHTML = "";
  langgraphTraceEl.innerHTML = "";
  langchainTraceEl.innerHTML = "";
  obsEmpty.hidden = false;
}

function renderAgentCards(cards) {
  if (!cards.length) {
    return "<p class='obs-muted'>No agent cards</p>";
  }

  return cards
    .map((card) => {
      const status = card.status || "online";
      const skills = (card.skills || [])
        .map((s) => (typeof s === "string" ? s : s.name || s.id))
        .filter(Boolean)
        .join(", ");

      return `
        <article class="agent-card" data-agent="${escapeAttr(card.agentId || "")}">
          <div class="agent-card-header">
            <span class="agent-card-name">${escapeHtml(card.name || card.agentId)}</span>
            <span class="agent-status ${escapeAttr(status)}">${escapeHtml(status)}</span>
          </div>
          <div class="agent-card-skills">${escapeHtml(skills || "—")}</div>
        </article>
      `;
    })
    .join("");
}

function renderFlowList(flow) {
  if (!flow.length) {
    return "<li class='obs-muted'>No active flow</li>";
  }

  return flow.map((edge) => `<li>${escapeHtml(edge)}</li>`).join("");
}

function renderA2ALogs(logs) {
  if (!logs.length) {
    return "<div class='obs-muted'>No A2A events</div>";
  }

  return logs
    .map((log) => {
      const status = log.status || "";
      const statusHtml = status
        ? `<span class="log-status ${escapeAttr(status)}">${escapeHtml(status)}</span> `
        : "";
      const ids = [
        log.taskId ? `task ${log.taskId.slice(0, 8)}` : "",
        log.contextId ? `ctx ${log.contextId.slice(0, 8)}` : "",
        log.artifactId ? `art ${log.artifactId.slice(0, 8)}` : "",
      ]
        .filter(Boolean)
        .join(" · ");

      return `
        <div class="a2a-log-line">
          <span>${escapeHtml(log.timestamp || "")}</span>
          <strong>${escapeHtml(log.agentId || "system")}</strong>
          ${statusHtml}
          <span>${escapeHtml(log.type || log.message || "")}</span>
          ${ids ? `<div class="log-ids">${escapeHtml(ids)}</div>` : ""}
        </div>
      `;
    })
    .join("");
}

function renderTaskViewer(tasks) {
  if (!tasks.length) {
    return "<p class='obs-muted'>No tasks</p>";
  }

  return tasks
    .map((task) => {
      const status = task.status || "WORKING";
      return `
        <div class="task-card">
          <div><strong>${escapeHtml(task.agentId || "agent")}</strong></div>
          <div class="task-status ${escapeAttr(status)}">${escapeHtml(status)}</div>
          <div>task ${escapeHtml((task.taskId || "").slice(0, 12))}…</div>
          <div>ctx ${escapeHtml((task.contextId || "").slice(0, 12))}…</div>
          ${
            task.artifactId
              ? `<div>artifact ${escapeHtml(task.artifactId.slice(0, 12))}…</div>`
              : ""
          }
        </div>
      `;
    })
    .join("");
}

function renderTraceList(items) {
  if (!items.length) {
    return "<li class='obs-muted'>—</li>";
  }

  return items.map((item) => `<li>${escapeHtml(String(item))}</li>`).join("");
}

function resetSidePanels() {
  tracePanel.hidden = true;
  recommendationsPanel.hidden = true;
  alertsPanel.hidden = true;
  standupsPanel.hidden = true;
  traceContent.innerHTML = "";
  recommendationsContent.innerHTML = "";
  alertsContent.innerHTML = "";
  standupsContent.innerHTML = "";
  panelEmpty.hidden = false;
}

function renderTrace(trace) {
  return trace
    .map((step) => {
      const key = Object.keys(step)[0] || "step";
      const value = step[key];
      return `
        <div class="trace-step">
          <div class="trace-key">${escapeHtml(key)}</div>
          <div class="trace-value">${escapeHtml(String(value))}</div>
        </div>
      `;
    })
    .join("");
}

function renderRecommendations(recommendations) {
  const items = splitListItems(recommendations);

  if (!items.length) {
    return `<p>${escapeHtml(String(recommendations))}</p>`;
  }

  return `<ul class="panel-list">${items
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("")}</ul>`;
}

function renderAlerts(data) {
  let html = "";

  if (data.risk_level) {
    html += `<span class="risk-level ${escapeAttr(data.risk_level)}">${escapeHtml(data.risk_level)}</span>`;
  }

  if (data.risk_explanation) {
    html += `<p>${escapeHtml(data.risk_explanation)}</p>`;
  }

  if (!data.alerts || data.alerts.length === 0) {
    html += `<p>No alerts.</p>`;
    return html;
  }

  html += data.alerts
    .map((alert) => {
      const details = [];

      if (alert.task) {
        details.push(`Task: ${alert.task}`);
      }
      if (alert.pr) {
        details.push(`PR: ${alert.pr}`);
      }
      if (alert.developer) {
        details.push(`Developer: ${alert.developer}`);
      }
      if (alert.message) {
        details.push(alert.message);
      }

      return `
        <div class="alert-item">
          <span class="alert-type">${escapeHtml(alert.type || "ALERT")}</span>
          ${details.length ? `<div>${escapeHtml(details.join(" · "))}</div>` : ""}
        </div>
      `;
    })
    .join("");

  return html;
}

function renderStandups(standups) {
  return standups
    .map((standup) => {
      return `
        <article class="standup-card">
          <h4>${escapeHtml(standup.developer || "Developer")}</h4>
          <div class="standup-section">
            <span>Yesterday</span>
            ${formatStandupList(standup.yesterday)}
          </div>
          <div class="standup-section">
            <span>Today</span>
            ${formatStandupList(standup.today)}
          </div>
          <div class="standup-section">
            <span>Blockers</span>
            ${formatStandupList(standup.blockers)}
          </div>
        </article>
      `;
    })
    .join("");
}

function formatStandupList(items) {
  if (!items || items.length === 0) {
    return "<em>None</em>";
  }

  if (Array.isArray(items)) {
    return `<ul class="panel-list">${items
      .map((item) => `<li>${escapeHtml(String(item))}</li>`)
      .join("")}</ul>`;
  }

  return escapeHtml(String(items));
}

function hasRecommendations(value) {
  if (!value) {
    return false;
  }

  if (typeof value === "string") {
    return value.trim().length > 0;
  }

  if (Array.isArray(value)) {
    return value.length > 0;
  }

  return true;
}

function splitListItems(text) {
  if (!text || typeof text !== "string") {
    return [];
  }

  return text
    .split(/\n|(?:^|\n)\s*[-*•]\s+/)
    .map((line) => line.trim())
    .filter(Boolean);
}

function createMessageElement(role, text) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  wrapper.appendChild(bubble);

  const meta = document.createElement("div");
  meta.className = "message-meta";
  meta.textContent = formatTime(new Date());
  wrapper.appendChild(meta);

  return wrapper;
}

function setLoading(loading) {
  isSending = loading;
  sendBtn.disabled = loading || !backendConnected;
  sendBtn.classList.toggle("loading", loading);
  messageInput.disabled = loading;
}

function scrollToBottom() {
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

function formatTime(date) {
  return date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function escapeAttr(text) {
  return String(text).replace(/[^a-z0-9_-]/gi, "");
}
