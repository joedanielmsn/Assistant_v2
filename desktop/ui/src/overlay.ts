import { invoke } from "@tauri-apps/api/core";
import { listen } from "@tauri-apps/api/event";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
type StreamEvent = { stream_id: string; kind: "delta" | "completed" | "cancelled" | "error"; content: string; error_message?: string | null };
let activeStreamId: string | null = null;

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
    <div class="overlay-actions"><button id="desktop" class="quiet">Open HLNA</button></div>
    <small class="privacy">Microphone off · Listening inactive</small>
  </main>`;

const statusNode = document.querySelector<HTMLDivElement>("#overlay-status")!;
const responseNode = document.querySelector<HTMLDivElement>("#overlay-caption")!;
const orbital = document.querySelector<HTMLDivElement>("#orbital")!;

async function refresh() {
  try {
    const status = await invoke<BackendStatus>("backend_status");
    statusNode.textContent = status.available ? "Present · Shared core connected" : "Present · Backend offline";
    statusNode.classList.toggle("online", status.available);
  } catch {
    statusNode.textContent = "HLNA Core unavailable";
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
    statusNode.textContent = update.kind === "completed" ? "Present · Ready" : update.kind === "cancelled" ? "Response stopped" : "Something went wrong";
  }
}).catch(() => { statusNode.textContent = "Live updates unavailable"; });

document.querySelector("#desktop")?.addEventListener("click", () => {
  void invoke("show_surface", { target: "main" });
});
document.querySelector("#hide")?.addEventListener("click", () => {
  void invoke("hide_self");
});
void refresh();
