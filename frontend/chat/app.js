const API_BASE = "http://127.0.0.1:8000";
const CHAT_URL = `${API_BASE}/chat?mode=llm`;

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

let isSending = false;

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
    });

    if (response.ok) {
      setConnectionStatus(true);
      return;
    }

    setConnectionStatus(false);
  } catch {
    setConnectionStatus(false);
  }
}

function setConnectionStatus(connected) {
  statusDot.classList.toggle("connected", connected);
  statusDot.classList.toggle("disconnected", !connected);
  statusLabel.textContent = connected ? "Connected" : "Disconnected";
}

async function onSubmit(event) {
  event.preventDefault();

  const message = messageInput.value.trim();

  if (!message || isSending) {
    return;
  }

  hideWelcome();
  appendUserMessage(message);
  messageInput.value = "";
  setLoading(true);

  try {
    const data = await sendChatRequest(message);
    appendAssistantMessage(data);
    renderSidePanels(data);
    setConnectionStatus(true);
  } catch (error) {
    let message = error.message || "Request failed.";

    if (message.includes("Failed to fetch")) {
      message +=
        " Open the UI via http://127.0.0.1:5500/chat/index.html (python -m http.server 5500 from frontend/) and ensure the backend is running.";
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
    badge.className = `intent-badge intent-${escapeAttr(data.intent)}`;
    badge.textContent = data.intent;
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
  sendBtn.disabled = loading;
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
