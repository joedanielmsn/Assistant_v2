import { invoke } from "@tauri-apps/api/core";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
type Conversation = { id: string; title: string | null; created_at: string; updated_at: string };
type Model = { name: string; modified_at?: string | null; size?: number | null };
type ModelProfile = { profile_id: string; label: string; description: string; active: boolean; assigned_model: string | null };
type Skill = { skill_id: string; name: string; description: string; tool_ids: string[]; version: number; source: string };
type Message = { id: string; conversation_id: string; role: string; content: string; created_at: string };
type StreamEvent = { stream_id: string; conversation_id: string; kind: "delta" | "completed" | "cancelled" | "error"; content: string; error_message?: string | null };

const root = document.querySelector<HTMLDivElement>("#app")!;
root.innerHTML = `
  <div class="shell">
    <aside class="sidebar glass">
      <div class="brand"><span class="brand-mark">H</span><div><strong>HLNA</strong><small>Personal intelligence</small></div></div>
      <nav><button class="nav active">◈ &nbsp; Chat</button><button class="nav" disabled>◇ &nbsp; Memory</button><button id="open-skills" class="nav">✧ &nbsp; Skills</button><button class="nav" disabled>◷ &nbsp; Activity</button><button class="nav" disabled>⚙ &nbsp; Settings</button></nav>
      <section class="conversation-history" aria-label="Recent conversations">
        <div class="history-heading"><span class="eyebrow">RECENT CONVERSATIONS</span></div>
        <div id="conversation-list" class="conversation-list" aria-label="Conversation history"></div>
      </section>
      <div class="sidebar-foot"><span class="pulse"></span><span id="backend-state">Connecting to shared core…</span></div>
    </aside>
    <main class="workspace">
      <header class="topbar"><div><span class="eyebrow">PERSONAL ASSISTANT</span><h1>Good to have you back.</h1><p class="muted">A quiet space to think, create and get things done.</p></div><button id="open-overlay" class="quiet">Open Helena Overlay</button></header>
      <section class="chat glass">
        <div class="chat-heading"><div><span class="eyebrow">WORKSPACE</span><h2>Conversation</h2></div><div class="chat-tools"><label class="model-picker profile-picker">Profile <select id="profile" aria-label="Assistant profile"><option value="focused">Focused</option><option value="gaming">Gaming</option></select></label><label class="model-picker">Model <select id="model" aria-label="Model"><option value="">Checking models…</option></select></label><button id="new-chat" class="primary">New conversation</button></div></div>
        <details id="skills-panel" class="skills-panel">
          <summary>First-party skills <span id="skills-summary">Loading skills…</span></summary>
          <p class="muted">Search skills by task. Skills provide guidance only; tool requests still pass through HLNA's capability broker.</p>
          <div class="skills-search">
            <input id="skill-search" type="search" maxlength="512" placeholder="Find a skill…" aria-label="Search skills">
            <button id="search-skills" type="button" class="quiet">Search</button>
            <button id="clear-skill-search" type="button" class="quiet">Clear</button>
          </div>
          <div id="skills-list" class="skills-list"></div>
        </details>
        <div id="status" class="status" role="status" aria-live="polite">Connecting to the shared HLNA backend…</div>
        <div id="messages" class="messages" aria-live="polite"><p class="muted empty">Create a conversation to begin.</p></div>
        <form id="composer" class="composer">
          <textarea id="message" rows="2" maxlength="64000" placeholder="Message HLNA…" aria-label="Message" disabled></textarea>
          <div class="composer-actions"><span class="muted">Enter to send · Shift+Enter for a new line</span><button id="cancel" type="button" class="quiet" hidden>Stop</button><button id="send" class="primary" type="submit" disabled>Send</button></div>
        </form>
      </section>
    </main>
  </div>`;

const statusNode = document.querySelector<HTMLDivElement>("#status")!;
const backendNode = document.querySelector<HTMLSpanElement>("#backend-state")!;
const messagesNode = document.querySelector<HTMLDivElement>("#messages")!;
const composer = document.querySelector<HTMLFormElement>("#composer")!;
const input = document.querySelector<HTMLTextAreaElement>("#message")!;
const sendButton = document.querySelector<HTMLButtonElement>("#send")!;
const cancelButton = document.querySelector<HTMLButtonElement>("#cancel")!;
const modelSelect = document.querySelector<HTMLSelectElement>("#model")!;
const profileSelect = document.querySelector<HTMLSelectElement>("#profile")!;
const skillsList = document.querySelector<HTMLDivElement>("#skills-list")!;
const skillsSummary = document.querySelector<HTMLSpanElement>("#skills-summary")!;
const skillSearchInput = document.querySelector<HTMLInputElement>("#skill-search")!;
const searchSkillsButton = document.querySelector<HTMLButtonElement>("#search-skills")!;
const clearSkillSearchButton = document.querySelector<HTMLButtonElement>("#clear-skill-search")!;
const skillsPanel = document.querySelector<HTMLDetailsElement>("#skills-panel")!;
let activeProfileId = "focused";
let cachedProfiles: ModelProfile[] = [];
let availableSkills: Skill[] = [];
const selectedSkillIds = new Set<string>();
let activeConversation: string | null = null;
let activeStream: string | null = null;
let cachedConversations: Conversation[] = [];
let sending = false;

function status(message: string) { statusNode.textContent = message; }
function confirmModelRelease() {
  return window.confirm("HLNA may ask the shared Ollama service to unload a model started during this session. Other apps using that same model may be affected. Continue?");
}
function setSending(value: boolean) {
  sending = value;
  input.disabled = value || !activeConversation;
  modelSelect.disabled = value;
  profileSelect.disabled = value;
  modelSelect.title = value ? "Model selection is locked until this response finishes or is stopped." : "Model changes apply to the next response.";
  sendButton.disabled = value || !activeConversation || !modelSelect.value;
  cancelButton.hidden = !value;
  document.querySelectorAll<HTMLInputElement>(".skill-toggle").forEach(toggle => { toggle.disabled = value; });
  skillSearchInput.disabled = value;
  searchSkillsButton.disabled = value;
  clearSkillSearchButton.disabled = value;
  renderConversationList(cachedConversations);
}
function updateSkillsSummary() {
  skillsSummary.textContent = `${selectedSkillIds.size} enabled`;
}
function renderSkills(skills: Skill[] = availableSkills) {
  skillsList.replaceChildren();
  if (!skills.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No matching skills. Try another task description.";
    skillsList.append(empty);
    updateSkillsSummary();
    return;
  }
  for (const skill of skills) {
    const label = document.createElement("label");
    label.className = "skill-item";
    const toggle = document.createElement("input");
    toggle.className = "skill-toggle";
    toggle.type = "checkbox";
    toggle.checked = selectedSkillIds.has(skill.skill_id);
    toggle.disabled = sending;
    toggle.addEventListener("change", () => {
      if (toggle.checked) selectedSkillIds.add(skill.skill_id);
      else selectedSkillIds.delete(skill.skill_id);
      updateSkillsSummary();
    });
    const details = document.createElement("span");
    details.className = "skill-details";
    const name = document.createElement("strong");
    name.textContent = skill.name;
    const description = document.createElement("span");
    description.textContent = skill.description;
    const provenance = document.createElement("small");
    provenance.textContent = `${skill.source} v${skill.version} · Brokered tools: ${skill.tool_ids.join(", ") || "none"}`;
    details.append(name, description, provenance);
    label.append(toggle, details);
    skillsList.append(label);
  }
  updateSkillsSummary();
}
async function searchSkills() {
  const query = skillSearchInput.value.trim();
  if (!query) {
    renderSkills();
    return;
  }
  try {
    const matches = await invoke<Skill[]>("host_request", {
      command: "skills.search", payload: { query }
    });
    renderSkills(matches);
  } catch (error) {
    const message = document.createElement("p");
    message.className = "muted";
    message.textContent = `Unable to search skills: ${String(error)}`;
    skillsList.replaceChildren(message);
  }
}
searchSkillsButton.addEventListener("click", () => { void searchSkills(); });
skillSearchInput.addEventListener("keydown", event => {
  if (event.key === "Enter") {
    event.preventDefault();
    void searchSkills();
  }
});
clearSkillSearchButton.addEventListener("click", () => {
  skillSearchInput.value = "";
  renderSkills();
});
async function loadSkills() {
  try {
    availableSkills = await invoke<Skill[]>("host_request", {
      command: "skills.list", payload: {}
    });
    renderSkills();
  } catch (error) {
    skillsSummary.textContent = "Unavailable";
    const message = document.createElement("p");
    message.className = "muted";
    message.textContent = `Unable to load skills: ${String(error)}`;
    skillsList.replaceChildren(message);
  }
}
function addMessage(role: string, content: string) {
  const article = document.createElement("article");
  article.className = `message ${role === "user" ? "user-message" : "assistant-message"}`;
  const label = document.createElement("span");
  label.className = "message-label";
  label.textContent = role === "user" ? "YOU" : "HELENA";
  const body = document.createElement("p");
  body.className = "message-content";
  body.textContent = content;
  article.append(label, body);
  messagesNode.append(article);
  messagesNode.scrollTop = messagesNode.scrollHeight;
  return body;
}
function renderMessages(items: Message[]) {
  messagesNode.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "muted empty";
    empty.textContent = "This conversation is ready. What would you like to work on?";
    messagesNode.append(empty);
    return;
  }
  for (const item of items) addMessage(item.role, item.content);
}
async function loadMessages() {
  if (!activeConversation) return;
  const items = await invoke<Message[]>("host_request", {
    command: "conversations.messages",
    payload: { conversation_id: activeConversation, limit: 500 }
  });
  renderMessages(items);
}
function renderConversationList(items: Conversation[]) {
  const list = document.querySelector<HTMLDivElement>("#conversation-list");
  if (!list) return;
  list.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "history-empty muted";
    empty.textContent = "Your recent conversations will appear here.";
    list.append(empty);
    return;
  }
  for (const item of items) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "conversation-item";
    button.textContent = item.title?.trim() || "Untitled conversation";
    button.title = button.textContent;
    button.disabled = sending;
    if (item.id === activeConversation) button.setAttribute("aria-current", "page");
    button.addEventListener("click", async () => {
      if (sending || item.id === activeConversation) return;
      const previousConversation = activeConversation;
      activeConversation = item.id;
      renderConversationList(cachedConversations);
      status("Loading conversation…");
      try {
        await loadMessages();
        status("Conversation loaded.");
      } catch (error) {
        activeConversation = previousConversation;
        status(`Unable to load conversation: ${String(error)}`);
      } finally {
        setSending(false);
      }
    });
    list.append(button);
  }
}
async function loadConversations() {
  const items = await invoke<Conversation[]>("host_request", {
    command: "conversations.list", payload: { limit: 30 }
  });
  cachedConversations = items;
  renderConversationList(items);
  return items;
}
async function createConversation() {
  const item = await invoke<Conversation>("host_request", {
    command: "conversations.create", payload: { title: "New conversation" }
  });
  activeConversation = item.id;
  await loadMessages();
  try {
    await loadConversations();
  } catch (error) {
    status(`Conversation created, but history could not refresh: ${String(error)}`);
  }
  input.disabled = false;
  input.focus();
  return item;
}
async function loadModels() {
  try {
    const models = await invoke<Model[]>("host_request", { command: "models.list", payload: {} });
    modelSelect.replaceChildren();
    for (const model of models) {
      const option = document.createElement("option");
      option.value = model.name;
      option.textContent = model.name;
      modelSelect.append(option);
    }
    if (!models.length) {
      const option = document.createElement("option");
      option.value = "";
      option.textContent = "No local models found";
      modelSelect.append(option);
    }
    sendButton.disabled = !activeConversation || !modelSelect.value;
  } catch (error) {
    modelSelect.replaceChildren(new Option("Ollama unavailable", ""));
    status(`Core connected, but models could not be loaded: ${String(error)}`);
  }
}
async function loadProfiles() {
  const items = await invoke<ModelProfile[]>("host_request", {
    command: "profiles.list", payload: {}
  });
  cachedProfiles = items;
  const active = items.find(item => item.active);
  if (active) {
    activeProfileId = active.profile_id;
    profileSelect.value = active.profile_id;
    applyAssignedModel(active);
  }
}
function applyAssignedModel(profile: ModelProfile) {
  if (!profile.assigned_model) return;
  const exists = Array.from(modelSelect.options).some(option => option.value === profile.assigned_model);
  if (exists) {
    modelSelect.value = profile.assigned_model;
  } else {
    modelSelect.value = "";
    status("The model assigned to " + profile.label + " is no longer installed. Choose another local model.");
  }
}
async function pollStream(streamId: string) {
  const assistantBody = addMessage("assistant", "");
  while (activeStream === streamId) {
    let event: StreamEvent;
    try {
      event = await invoke<StreamEvent>("host_request", {
        command: "chat.next_event",
        payload: { stream_id: streamId, timeout: 1 }
      });
    } catch (error) {
      const message = String(error);
      if (message.toLowerCase().includes("timeout")) continue;
      status(`The response stream ended unexpectedly: ${message}`);
      break;
    }
    if (event.kind === "delta") {
      assistantBody.textContent += event.content;
      messagesNode.scrollTop = messagesNode.scrollHeight;
      continue;
    }
    if (event.kind === "completed") status("Response complete.");
    else if (event.kind === "cancelled") status("Response stopped.");
    else status(event.error_message || "The response could not be completed.");
    break;
  }
  activeStream = null;
  setSending(false);
  try {
    await loadMessages();
    await loadConversations();
  } catch (error) {
    status(`Unable to refresh conversation: ${String(error)}`);
  }
}
async function sendMessage(content: string) {
  if (sending || !content.trim()) return false;
  try {
    if (!activeConversation) await createConversation();
    const model = modelSelect.value;
    if (!model) { status("Select an available local model before sending."); return false; }
    const previousAssignment = cachedProfiles.find(item => item.profile_id === activeProfileId)?.assigned_model;
    if (previousAssignment && previousAssignment !== model && !confirmModelRelease()) return false;
    setSending(true);
    status("Helena is thinking…");
    const assigned = await invoke<ModelProfile>("host_request", {
      command: "profiles.assign_model",
      payload: { profile_id: activeProfileId, model_name: model }
    });
    cachedProfiles = cachedProfiles.map(item => item.profile_id === activeProfileId ? assigned : item);
    const result = await invoke<{ stream_id: string }>("host_request", {
      command: "chat.start",
      payload: {
        conversation_id: activeConversation,
        content: content.trim(),
        model,
        skill_ids: [...selectedSkillIds]
      }
    });
    activeStream = result.stream_id;
    await loadMessages();
    void pollStream(result.stream_id);
    return true;
  } catch (error) {
    activeStream = null;
    setSending(false);
    status(`Unable to send message: ${String(error)}`);
    return false;
  }
}

document.querySelector("#new-chat")?.addEventListener("click", async () => {
  if (sending) return;
  try { await createConversation(); status("New conversation ready."); }
  catch (error) { status(String(error)); }
});
document.querySelector("#open-overlay")?.addEventListener("click", () => {
  void invoke("show_surface", { target: "helena-overlay" });
});
document.querySelector("#open-skills")?.addEventListener("click", () => {
  skillsPanel.open = !skillsPanel.open;
  if (skillsPanel.open) skillsPanel.scrollIntoView({ block: "nearest" });
});
modelSelect.addEventListener("change", () => { sendButton.disabled = sending || !activeConversation || !modelSelect.value; });
profileSelect.addEventListener("change", async () => {
  if (sending) return;
  const requested = profileSelect.value;
  const previousAssignment = cachedProfiles.find(item => item.profile_id === activeProfileId)?.assigned_model;
  const nextAssignment = cachedProfiles.find(item => item.profile_id === requested)?.assigned_model;
  if (previousAssignment && previousAssignment !== nextAssignment && !confirmModelRelease()) {
    profileSelect.value = activeProfileId;
    return;
  }
  try {
    const selected = await invoke<ModelProfile>("host_request", {
      command: "profiles.select", payload: { profile_id: requested }
    });
    activeProfileId = selected.profile_id;
    cachedProfiles = cachedProfiles.map(item => ({ ...item, active: item.profile_id === activeProfileId }));
    applyAssignedModel(selected);
    if (!selected.assigned_model) status(selected.label + " profile selected. Choose a model; it will be saved to this profile when you send.");
    sendButton.disabled = !activeConversation || !modelSelect.value;
  } catch (error) {
    profileSelect.value = activeProfileId;
    status("Unable to switch profile: " + String(error));
  }
});
composer.addEventListener("submit", event => {
  event.preventDefault();
  const content = input.value;
  if (!content.trim()) return;
  input.value = "";
  void sendMessage(content).then(sent => {
    if (!sent && !input.value) input.value = content;
  });
});
input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    composer.requestSubmit();
  }
});
cancelButton.addEventListener("click", async () => {
  if (!activeStream) return;
  cancelButton.disabled = true;
  try {
    await invoke("host_request", { command: "chat.cancel", payload: { stream_id: activeStream } });
    status("Stopping response…");
  } catch (error) { status(String(error)); }
  finally { cancelButton.disabled = false; }
});

async function start() {
  try {
    const backend = await invoke<BackendStatus>("backend_status");
    backendNode.textContent = backend.available ? "Shared core online" : "Backend offline";
    backendNode.classList.toggle("online", backend.available);
    status(backend.detail);
    if (!backend.available) return;
    await loadModels();
    await loadSkills();
    await loadProfiles();
    const conversations = await loadConversations();
    if (conversations.length) {
      activeConversation = conversations[0].id;
      await loadMessages();
    } else {
      await createConversation();
    }
    input.disabled = !activeConversation;
    sendButton.disabled = !activeConversation || !modelSelect.value;
  } catch (error) {
    status(`HLNA Core unavailable: ${String(error)}`);
    backendNode.textContent = "Backend offline";
  }
}
void start();
