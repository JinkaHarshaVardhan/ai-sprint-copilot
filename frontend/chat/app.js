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

let isSending = false;

let backendConnected = false;

document.addEventListener("DOMContentLoaded", () => {
  checkBackendStatus();
  bindEvents();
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
      await preloadAgentCards();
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
