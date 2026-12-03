import { invoke } from "@tauri-apps/api/core";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
type Conversation = { id: string; title: string | null; created_at: string; updated_at: string };

const root = document.querySelector<HTMLDivElement>("#app")!;
root.innerHTML = `
  <div class="shell">
    <aside class="sidebar glass">
      <div class="brand"><span class="brand-mark">H</span><div><strong>HLNA</strong><small>Personal intelligence</small></div></div>
      <nav><button class="nav active">◈ &nbsp; Chat</button><button class="nav" disabled>◇ &nbsp; Memory</button><button class="nav" disabled>✧ &nbsp; Skills</button><button class="nav" disabled>◷ &nbsp; Activity</button><button class="nav" disabled>⚙ &nbsp; Settings</button></nav>
      <div class="sidebar-foot"><span class="pulse"></span><span id="backend-state">Checking shared core…</span></div>
    </aside>
    <main class="workspace">
      <header class="topbar"><div><span class="eyebrow">PERSONAL ASSISTANT</span><h1>Good to have you back.</h1></div><button id="open-overlay" class="quiet">Open Helena Overlay</button></header>
      <section class="chat glass">
        <div class="chat-heading"><div><span class="eyebrow">WORKSPACE</span><h2>Conversations</h2></div><button id="new-chat" class="primary">New conversation</button></div>
        <div id="status" class="status">Connecting to the shared HLNA backend…</div>
        <div id="conversation-list" class="conversation-list"><p class="muted">Conversation history will appear here when the sidecar is packaged.</p></div>
        <div class="composer"><textarea id="message" rows="2" placeholder="Chat composition will be connected in the next UI milestone." disabled></textarea><button disabled>Send</button></div>
      </section>
    </main>
  </div>`;

const statusNode = document.querySelector<HTMLDivElement>("#status")!;
const backendNode = document.querySelector<HTMLSpanElement>("#backend-state")!;
const listNode = document.querySelector<HTMLDivElement>("#conversation-list")!;

function escapeHtml(value: string) {
  return value.replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]!));
}

async function refresh() {
  try {
    const status = await invoke<BackendStatus>("backend_status");
    statusNode.textContent = status.detail;
    backendNode.textContent = status.available ? "Shared core online" : "Backend offline";
    backendNode.classList.toggle("online", status.available);
    if (!status.available) return;
    const conversations = await invoke<Conversation[]>("host_request", {
      command: "conversations.list",
      payload: { limit: 30 }
    });
    listNode.innerHTML = conversations.length
      ? conversations.map(item => `<article class="conversation"><strong>${escapeHtml(item.title || "New conversation")}</strong><small>${escapeHtml(item.id)}</small></article>`).join("")
      : '<p class="muted">No conversations yet. Create one to get started.</p>';
  } catch (error) {
    statusNode.textContent = String(error);
    backendNode.textContent = "Backend unavailable";
  }
}

document.querySelector("#new-chat")?.addEventListener("click", async () => {
  try {
    await invoke("host_request", { command: "conversations.create", payload: { title: "New conversation" } });
    await refresh();
  } catch (error) {
    statusNode.textContent = String(error);
  }
});
document.querySelector("#open-overlay")?.addEventListener("click", () => {
  void invoke("show_surface", { target: "helena-overlay" });
});
void refresh();
