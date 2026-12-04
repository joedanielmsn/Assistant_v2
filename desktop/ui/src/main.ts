import { invoke } from "@tauri-apps/api/core";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
type Conversation = { id: string; title: string | null; created_at: string; updated_at: string };
type Model = { name: string; modified_at?: string | null; size?: number | null };
type ModelProfile = { profile_id: string; label: string; description: string; active: boolean; assigned_model: string | null };
type Skill = { skill_id: string; name: string; description: string; tool_ids: string[]; version: number; source: string };
type MemoryItem = { id: string; kind: string; content: string; tags: string[]; source: string; used_count: number };
type ActivityEntry = { occurred_at: number; tool_id: string; operation: string; risk: string; effect: string; reason: string; approved_by: string | null };
type Capability = { tool_id: string; operation: string; function_name: string; description: string; risk: string; effect: string; arguments: string[]; reason: string };
type WorkspaceRoot = { id: string; label: string; path: string; created_at: string };
type Message = { id: string; conversation_id: string; role: string; content: string; created_at: string };
type StreamEvent = { stream_id: string; conversation_id: string; kind: "delta" | "completed" | "cancelled" | "error"; content: string; error_message?: string | null };

const root = document.querySelector<HTMLDivElement>("#app")!;
root.innerHTML = `
  <div class="shell">
    <aside class="sidebar glass">
      <div class="brand"><span class="brand-mark">H</span><div><strong>HLNA</strong><small>Personal intelligence</small></div></div>
      <nav><button class="nav active">◈ &nbsp; Chat</button><button id="open-memory" class="nav">◇ &nbsp; Memory</button><button id="open-skills" class="nav">✧ &nbsp; Skills</button><button id="open-workspace" class="nav">⌂ &nbsp; Workspace</button><button id="open-activity" class="nav">◷ &nbsp; Activity</button><button id="open-permissions" class="nav">⚙ &nbsp; Permissions</button></nav>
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
        <details id="memory-panel" class="skills-panel">
          <summary>Memory <span id="memory-summary">Loading…</span></summary>
          <p class="muted">Notes saved here are recalled for relevant messages. HLNA never writes memory on its own, and anything saved can be edited or deleted.</p>
          <form id="memory-form" class="memory-form">
            <select id="memory-kind" aria-label="Memory kind"><option value="preference">Preference</option><option value="fact">Fact</option><option value="project">Project</option></select>
            <input id="memory-content" type="text" maxlength="1000" required placeholder="Something HLNA should remember…" aria-label="Memory content">
            <input id="memory-tags" type="text" maxlength="128" placeholder="tags (optional)" aria-label="Memory tags">
            <button id="memory-save" type="submit" class="primary">Save</button>
          </form>
          <div id="memory-list" class="memory-list"></div>
          <button id="clear-memory" type="button" class="quiet">Delete all memories</button>
        </details>
        <details id="activity-panel" class="skills-panel">
          <summary>Activity <span id="activity-summary">Loading…</span></summary>
          <p class="muted">Every capability decision the broker has recorded. Arguments and secrets are never stored.</p>
          <button id="refresh-activity" type="button" class="quiet">Refresh</button>
          <div id="activity-list" class="activity-list"></div>
        </details>
        <details id="permissions-panel" class="skills-panel">
          <summary>Permissions <span id="permissions-summary">Loading…</span></summary>
          <p class="muted">Read-only view of what HLNA can invoke, the risk it carries and the exact policy rule behind it.</p>
          <div id="permissions-list" class="permissions-list"></div>
          <p class="muted">Conversations, memory and the capability audit are stored only in your local HLNA data folder. Nothing is sent anywhere; cloud providers are not implemented yet.</p>
        </details>
        <details id="workspace-panel" class="skills-panel">
          <summary>Workspace <span id="workspace-summary">Loading…</span></summary>
          <p class="muted">HLNA can read text files inside these folders and nothing else: no writes, no renaming, no execution, and credential-like files are refused.</p>
          <form id="workspace-form" class="memory-form">
            <input id="workspace-path" type="text" maxlength="512" required placeholder="Folder path, e.g. C:\Users\you\Projects\app" aria-label="Workspace folder path">
            <input id="workspace-label" type="text" maxlength="80" placeholder="label (optional)" aria-label="Workspace folder label">
            <button id="workspace-add" type="submit" class="primary">Add folder</button>
          </form>
          <div id="workspace-list" class="activity-list"></div>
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
const memoryPanel = document.querySelector<HTMLDetailsElement>("#memory-panel")!;
const memorySummary = document.querySelector<HTMLSpanElement>("#memory-summary")!;
const memoryList = document.querySelector<HTMLDivElement>("#memory-list")!;
const memoryForm = document.querySelector<HTMLFormElement>("#memory-form")!;
const memoryKind = document.querySelector<HTMLSelectElement>("#memory-kind")!;
const memoryContent = document.querySelector<HTMLInputElement>("#memory-content")!;
const memoryTags = document.querySelector<HTMLInputElement>("#memory-tags")!;
const memorySaveButton = document.querySelector<HTMLButtonElement>("#memory-save")!;
const clearMemoryButton = document.querySelector<HTMLButtonElement>("#clear-memory")!;
const activityPanel = document.querySelector<HTMLDetailsElement>("#activity-panel")!;
const activitySummary = document.querySelector<HTMLSpanElement>("#activity-summary")!;
const activityList = document.querySelector<HTMLDivElement>("#activity-list")!;
const refreshActivityButton = document.querySelector<HTMLButtonElement>("#refresh-activity")!;
const permissionsPanel = document.querySelector<HTMLDetailsElement>("#permissions-panel")!;
const permissionsSummary = document.querySelector<HTMLSpanElement>("#permissions-summary")!;
const permissionsList = document.querySelector<HTMLDivElement>("#permissions-list")!;
const workspacePanel = document.querySelector<HTMLDetailsElement>("#workspace-panel")!;
const workspaceSummary = document.querySelector<HTMLSpanElement>("#workspace-summary")!;
const workspaceList = document.querySelector<HTMLDivElement>("#workspace-list")!;
const workspaceForm = document.querySelector<HTMLFormElement>("#workspace-form")!;
const workspacePath = document.querySelector<HTMLInputElement>("#workspace-path")!;
const workspaceLabel = document.querySelector<HTMLInputElement>("#workspace-label")!;
const workspaceAddButton = document.querySelector<HTMLButtonElement>("#workspace-add")!;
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
function renderMemory(items: MemoryItem[]) {
  memoryList.replaceChildren();
  memorySummary.textContent = items.length ? `${items.length} saved` : "none saved";
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "Nothing saved yet. Memory is only ever written by you.";
    memoryList.append(empty);
    return;
  }
  for (const item of items) {
    const row = document.createElement("article");
    row.className = "memory-item";
    const head = document.createElement("div");
    head.className = "memory-head";
    const kind = document.createElement("span");
    kind.className = "memory-kind";
    kind.textContent = item.kind;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "memory-delete";
    remove.textContent = "Delete";
    remove.setAttribute("aria-label", `Delete memory: ${item.content.slice(0, 60)}`);
    remove.addEventListener("click", () => { void deleteMemory(item.id); });
    head.append(kind, remove);
    const body = document.createElement("p");
    body.className = "memory-content";
    body.textContent = item.content;
    row.append(head, body);
    if (item.tags.length) {
      const tags = document.createElement("small");
      tags.className = "memory-tags";
      tags.textContent = item.tags.join(" · ");
      row.append(tags);
    }
    memoryList.append(row);
  }
}
async function loadMemory() {
  try {
    const items = await invoke<MemoryItem[]>("host_request", {
      command: "memory.list", payload: { limit: 100 }
    });
    renderMemory(items);
  } catch (error) {
    memorySummary.textContent = "Unavailable";
    status(`Unable to load memory: ${String(error)}`);
  }
}
async function saveMemory() {
  const content = memoryContent.value.trim();
  if (!content) return;
  memorySaveButton.disabled = true;
  try {
    await invoke("host_request", {
      command: "memory.add",
      payload: {
        content,
        kind: memoryKind.value,
        tags: memoryTags.value.split(/[,\s]+/).filter(Boolean)
      }
    });
    memoryContent.value = "";
    memoryTags.value = "";
    await loadMemory();
    status("Memory saved.");
  } catch (error) {
    status(`Unable to save memory: ${String(error)}`);
  } finally {
    memorySaveButton.disabled = false;
  }
}
async function deleteMemory(memoryId: string) {
  try {
    await invoke("host_request", { command: "memory.delete", payload: { memory_id: memoryId } });
    await loadMemory();
    status("Memory deleted.");
  } catch (error) {
    status(`Unable to delete memory: ${String(error)}`);
  }
}
async function clearMemory() {
  if (!window.confirm("Delete every saved memory? This cannot be undone.")) return;
  try {
    const result = await invoke<{ deleted: number }>("host_request", {
      command: "memory.clear", payload: {}
    });
    await loadMemory();
    status(`Deleted ${result.deleted} memories.`);
  } catch (error) {
    status(`Unable to clear memory: ${String(error)}`);
  }
}
function renderActivity(items: ActivityEntry[]) {
  activityList.replaceChildren();
  activitySummary.textContent = items.length ? `${items.length} recorded` : "empty";
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No capability has been used yet.";
    activityList.append(empty);
    return;
  }
  for (const item of items) {
    const row = document.createElement("article");
    row.className = "activity-item";
    const head = document.createElement("div");
    head.className = "activity-head";
    const name = document.createElement("strong");
    name.textContent = `${item.tool_id}.${item.operation}`;
    const effect = document.createElement("span");
    effect.className = `effect-chip effect-${item.effect}`;
    effect.textContent = item.effect;
    head.append(name, effect);
    const meta = document.createElement("small");
    meta.className = "muted";
    meta.textContent = `${new Date(item.occurred_at * 1000).toLocaleString()} · ${item.risk} risk · ${item.reason}`;
    row.append(head, meta);
    activityList.append(row);
  }
}
function renderCapabilities(items: Capability[]) {
  permissionsList.replaceChildren();
  permissionsSummary.textContent = `${items.length} capabilities`;
  for (const item of items) {
    const row = document.createElement("article");
    row.className = "permission-item";
    const head = document.createElement("div");
    head.className = "activity-head";
    const name = document.createElement("strong");
    name.textContent = `${item.tool_id}.${item.operation}`;
    const effect = document.createElement("span");
    effect.className = `effect-chip effect-${item.effect}`;
    effect.textContent = item.effect;
    head.append(name, effect);
    const facts = document.createElement("small");
    facts.className = "permission-facts";
    facts.textContent = `${item.risk} risk · arguments: ${item.arguments.join(", ") || "none"}`;
    const description = document.createElement("p");
    description.className = "memory-content";
    description.textContent = item.description;
    const reason = document.createElement("small");
    reason.className = "muted";
    reason.textContent = item.reason;
    row.append(head, facts, description, reason);
    permissionsList.append(row);
  }
}
async function loadActivity() {
  try {
    const items = await invoke<ActivityEntry[]>("host_request", {
      command: "activity.list", payload: { limit: 50 }
    });
    renderActivity(items);
  } catch (error) {
    activitySummary.textContent = "Unavailable";
    status(`Unable to load activity: ${String(error)}`);
  }
}
async function loadCapabilities() {
  try {
    const items = await invoke<Capability[]>("host_request", {
      command: "permissions.list", payload: {}
    });
    renderCapabilities(items);
  } catch (error) {
    permissionsSummary.textContent = "Unavailable";
    status(`Unable to load permissions: ${String(error)}`);
  }
}
function renderWorkspaces(items: WorkspaceRoot[]) {
  workspaceList.replaceChildren();
  workspaceSummary.textContent = items.length ? `${items.length} granted` : "none granted";
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No folders granted. HLNA cannot read any file yet.";
    workspaceList.append(empty);
    return;
  }
  for (const item of items) {
    const row = document.createElement("article");
    row.className = "activity-item";
    const head = document.createElement("div");
    head.className = "activity-head";
    const name = document.createElement("strong");
    name.textContent = item.label;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "memory-delete";
    remove.textContent = "Revoke";
    remove.setAttribute("aria-label", `Revoke access to ${item.label}`);
    remove.addEventListener("click", () => { void removeWorkspace(item.id); });
    head.append(name, remove);
    const path = document.createElement("small");
    path.className = "permission-facts";
    path.textContent = item.path;
    row.append(head, path);
    workspaceList.append(row);
  }
}
async function loadWorkspaces() {
  try {
    const items = await invoke<WorkspaceRoot[]>("host_request", {
      command: "workspace.list", payload: {}
    });
    renderWorkspaces(items);
  } catch (error) {
    workspaceSummary.textContent = "Unavailable";
    status(`Unable to load workspace folders: ${String(error)}`);
  }
}
async function addWorkspace() {
  const path = workspacePath.value.trim();
  if (!path) return;
  workspaceAddButton.disabled = true;
  try {
    await invoke("host_request", {
      command: "workspace.add",
      payload: { path, label: workspaceLabel.value.trim() || undefined }
    });
    workspacePath.value = "";
    workspaceLabel.value = "";
    await loadWorkspaces();
    status("Workspace folder granted.");
  } catch (error) {
    status(`Unable to grant that folder: ${String(error)}`);
  } finally {
    workspaceAddButton.disabled = false;
  }
}
async function removeWorkspace(rootId: string) {
  try {
    await invoke("host_request", { command: "workspace.remove", payload: { root_id: rootId } });
    await loadWorkspaces();
    status("Workspace folder revoked.");
  } catch (error) {
    status(`Unable to revoke that folder: ${String(error)}`);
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
document.querySelector("#open-memory")?.addEventListener("click", () => {
  memoryPanel.open = !memoryPanel.open;
  if (memoryPanel.open) memoryPanel.scrollIntoView({ block: "nearest" });
});
memoryForm.addEventListener("submit", event => {
  event.preventDefault();
  void saveMemory();
});
clearMemoryButton.addEventListener("click", () => { void clearMemory(); });
document.querySelector("#open-activity")?.addEventListener("click", () => {
  activityPanel.open = !activityPanel.open;
  if (activityPanel.open) {
    activityPanel.scrollIntoView({ block: "nearest" });
    void loadActivity();
  }
});
document.querySelector("#open-permissions")?.addEventListener("click", () => {
  permissionsPanel.open = !permissionsPanel.open;
  if (permissionsPanel.open) {
    permissionsPanel.scrollIntoView({ block: "nearest" });
    void loadCapabilities();
  }
});
refreshActivityButton.addEventListener("click", () => { void loadActivity(); });
document.querySelector("#open-workspace")?.addEventListener("click", () => {
  workspacePanel.open = !workspacePanel.open;
  if (workspacePanel.open) {
    workspacePanel.scrollIntoView({ block: "nearest" });
    void loadWorkspaces();
  }
});
workspaceForm.addEventListener("submit", event => {
  event.preventDefault();
  void addWorkspace();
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
    await loadMemory();
    await loadActivity();
    await loadCapabilities();
    await loadWorkspaces();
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
