const SESSION_KEY = "fitness-agent-session-id";

function getSessionId() {
  let sessionId = sessionStorage.getItem(SESSION_KEY);
  if (!sessionId) {
    sessionId = crypto.randomUUID();
    sessionStorage.setItem(SESSION_KEY, sessionId);
  }
  return sessionId;
}

const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("message-input");

function addMessage(text, role, sources = []) {
  const el = document.createElement("div");
  el.className = `message ${role}`;
  el.textContent = text;

  if (sources.length > 0) {
    const sourcesEl = document.createElement("div");
    sourcesEl.className = "sources";
    sourcesEl.textContent = "Fontes: ";
    sources.forEach((url, i) => {
      const a = document.createElement("a");
      a.href = url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = `[${i + 1}]`;
      sourcesEl.appendChild(a);
      sourcesEl.append(" ");
    });
    el.appendChild(sourcesEl);
  }

  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

formEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = inputEl.value.trim();
  if (!message) return;

  addMessage(message, "user");
  inputEl.value = "";
  inputEl.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: getSessionId(), message }),
    });
    const data = await response.json();
    addMessage(data.reply, "agent", data.sources || []);
  } catch (err) {
    addMessage(
      "Erro ao conectar com o servidor. Tente novamente em instantes.",
      "agent"
    );
  } finally {
    inputEl.disabled = false;
    inputEl.focus();
  }
});
