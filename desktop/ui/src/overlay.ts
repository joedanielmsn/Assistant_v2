import { invoke } from "@tauri-apps/api/core";
import { listen } from "@tauri-apps/api/event";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
type Conversation = { id: string; title: string | null };
type Model = { name: string };
type ModelProfile = { profile_id: string; label: string; active: boolean; assigned_model: string | null };
type StreamEvent = { stream_id: string; kind: "delta" | "completed" | "cancelled" | "error"; content: string; error_message?: string | null };

let conversationId: string | null = null;
let assignedModel: string | null = null;
let activeStreamId: string | null = null;
let ownedStreamId: string | null = null;
let sending = false;

const root = document.querySelector<HTMLDivElement>("#overlay")!;
root.innerHTML = `
  <main class="helena-card glass">
    <header class="overlay-drag" data-tauri-drag-region aria-label="Move Helena overlay">
      <span class="overlay-grip" data-tauri-drag-region></span><span class="overlay-caption" data-tauri-drag-region>HELENA · COMPANION</span>
      <button id="hide" class="icon-button" aria-label="Hide overlay" title="Hide">×</button>
    </header>
    <div class="orbital" id="orbital" aria-hidden="true"><div class="orbital-core"><span>H</span></div><i class="orbit orbit-one"></i><i class="orbit orbit-two"></i></div>
    <div class="helena-name">HELENA</div>
    <div class="helena-subtitle">The One Who Waits</div>
    <div id="overlay-status" class="overlay-status" role="status" aria-live="polite">Connecting to HLNA Core…</div>
    <div id="overlay-caption" class="overlay-response">Here when you need me.</div>
    <form id="overlay-composer" class="overlay-composer">
      <textarea id="overlay-message" rows="2" maxlength="12000" placeholder="Talk to Helena…" aria-label="Message Helena" disabled></textarea>
      <div class="overlay-actions">
        <button id="desktop" type="button" class="quiet">Open HLNA</button>
        <span class="overlay-action-spacer"></span>
        <button id="stop" type="button" class="quiet" hidden>Stop</button>
        <button id="send" type="submit" class="primary" disabled>Send</button>
      </div>
    </form>
    <small class="privacy">Microphone off · Listening inactive</small>
  </main>`;

const statusNode = document.querySelector<HTMLDivElement>("#overlay-status")!;
const responseNode = document.querySelector<HTMLDivElement>("#overlay-caption")!;
const orbital = document.querySelector<HTMLDivElement>("#orbital")!;
const composer = document.querySelector<HTMLFormElement>("#overlay-composer")!;
const input = document.querySelector<HTMLTextAreaElement>("#overlay-message")!;
const sendButton = document.querySelector<HTMLButtonElement>("#send")!;
const stopButton = document.querySelector<HTMLButtonElement>("#stop")!;

function setSending(value: boolean) {
  sending = value;
  input.disabled = value || !assignedModel || !conversationId;
  sendButton.disabled = value || !assignedModel || !conversationId || !input.value.trim();
  stopButton.hidden = !value;
}

async function refresh() {
  try {
    const status = await invoke<BackendStatus>("backend_status");
    statusNode.textContent = status.available ? "Present · Shared core connected" : "Present · Backend offline";
    statusNode.classList.toggle("online", status.available);
    if (!status.available) return;

    const [profiles, models, conversations] = await Promise.all([
      invoke<ModelProfile[]>("host_request", { command: "profiles.list", payload: {} }),
      invoke<Model[]>("host_request", { command: "models.list", payload: {} }),
      invoke<Conversation[]>("host_request", { command: "conversations.list", payload: { limit: 1 } })
    ]);
    const activeProfile = profiles.find(profile => profile.active);
    assignedModel = activeProfile?.assigned_model ?? null;
    if (!assignedModel) {
      statusNode.textContent = "Choose a model in HLNA Desktop to use the overlay";
    } else if (!models.some(model => model.name === assignedModel)) {
      assignedModel = null;
      statusNode.textContent = "Your profile model is not installed · Open HLNA to choose another";
    } else {
      statusNode.textContent = `Ready · ${activeProfile?.label ?? "Active profile"}`;
    }

    if (conversations.length) {
      conversationId = conversations[0].id;
    } else {
      const created = await invoke<Conversation>("host_request", {
        command: "conversations.create", payload: { title: "Helena Overlay" }
      });
      conversationId = created.id;
    }
    input.disabled = !assignedModel || !conversationId;
    sendButton.disabled = !assignedModel || !conversationId;
  } catch (error) {
    statusNode.textContent = `HLNA Core unavailable: ${String(error)}`;
  }
}

async function pollStream(streamId: string) {
  while (ownedStreamId === streamId) {
    try {
      const event = await invoke<StreamEvent>("host_request", {
        command: "chat.next_event",
        payload: { stream_id: streamId, timeout: 1 }
      });
      if (event.kind !== "delta") {
        if (ownedStreamId === streamId) {
          ownedStreamId = null;
          if (activeStreamId === streamId) activeStreamId = null;
          orbital.classList.remove("speaking");
          setSending(false);
        }
        break;
      }
    } catch (error) {
      if (String(error).toLowerCase().includes("timeout")) continue;
      if (ownedStreamId === streamId) {
        ownedStreamId = null;
        if (activeStreamId === streamId) activeStreamId = null;
        setSending(false);
        statusNode.textContent = `Response stream ended: ${String(error)}`;
      }
      break;
    }
  }
}

async function sendMessage(content: string): Promise<boolean> {
  if (sending || !content.trim() || !assignedModel || !conversationId) return false;
  setSending(true);
  responseNode.textContent = "";
  statusNode.textContent = "Thinking";
  try {
    const result = await invoke<{ stream_id: string }>("host_request", {
      command: "chat.start",
      payload: { conversation_id: conversationId, content: content.trim(), model: assignedModel }
    });
    activeStreamId = result.stream_id;
    ownedStreamId = result.stream_id;
    void pollStream(result.stream_id);
    return true;
  } catch (error) {
    setSending(false);
    statusNode.textContent = `Unable to send: ${String(error)}`;
    return false;
  }
}

void listen<{ stream_id: string }>("hlna://chat-started", event => {
  activeStreamId = event.payload.stream_id;
  responseNode.textContent = "";
  orbital.classList.remove("speaking");
  statusNode.textContent = "Thinking";
}).catch(() => { statusNode.textContent = "Live updates unavailable"; });

void listen<StreamEvent>("hlna://chat-event", event => {
  const update = event.payload;
  if (activeStreamId && update.stream_id !== activeStreamId) return;
  if (!activeStreamId) {
    activeStreamId = update.stream_id;
    responseNode.textContent = "";
  }
  if (update.kind === "delta") {
    orbital.classList.add("speaking");
    statusNode.textContent = "Speaking";
    responseNode.textContent += update.content;
  } else {
    orbital.classList.remove("speaking");
    statusNode.textContent = update.kind === "completed" ? "Present · Ready" : update.kind === "cancelled" ? "Response stopped" : (update.error_message || "Something went wrong");
    if (activeStreamId === update.stream_id) activeStreamId = null;
    if (ownedStreamId === update.stream_id) {
      ownedStreamId = null;
      setSending(false);
    }
  }
}).catch(() => { statusNode.textContent = "Live updates unavailable"; });

composer.addEventListener("submit", event => {
  event.preventDefault();
  const content = input.value;
  if (!content.trim() || sending) return;
  input.value = "";
  sendButton.disabled = true;
  void sendMessage(content).then(sent => {
    if (!sent && !input.value) input.value = content;
    sendButton.disabled = sending || !assignedModel || !conversationId || !input.value.trim();
  });
});
input.addEventListener("input", () => {
  sendButton.disabled = sending || !assignedModel || !conversationId || !input.value.trim();
});
input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    composer.requestSubmit();
  }
});
stopButton.addEventListener("click", async () => {
  if (!ownedStreamId) return;
  stopButton.disabled = true;
  try {
    await invoke("host_request", { command: "chat.cancel", payload: { stream_id: ownedStreamId } });
    statusNode.textContent = "Stopping response…";
  } catch (error) {
    statusNode.textContent = String(error);
  } finally {
    stopButton.disabled = false;
  }
});

document.querySelector("#desktop")?.addEventListener("click", () => {
  void invoke("show_surface", { target: "main" });
});
document.querySelector("#hide")?.addEventListener("click", () => {
  void invoke("hide_self");
});
void listen("hlna://profile-changed", () => {
  void refresh();
}).catch(() => { statusNode.textContent = "Profile updates unavailable"; });
void refresh();
