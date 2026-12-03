import { invoke } from "@tauri-apps/api/core";
import "./style.css";

type BackendStatus = { available: boolean; detail: string };
const root = document.querySelector<HTMLDivElement>("#overlay")!;
root.innerHTML = `
  <main class="helena-card glass">
    <div class="orbital"><div class="orbital-core"><span>H</span></div></div>
    <div class="helena-name">HELENA</div>
    <div class="helena-subtitle">The One Who Waits</div>
    <div id="overlay-status" class="overlay-status">Connecting to HLNA Core…</div>
    <div class="overlay-actions"><button id="desktop" class="quiet">Open HLNA</button><button id="hide" class="quiet">Hide</button></div>
    <small class="privacy">Microphone inactive · Listening off</small>
  </main>`;

async function refresh() {
  const node = document.querySelector<HTMLDivElement>("#overlay-status")!;
  try {
    const status = await invoke<BackendStatus>("backend_status");
    node.textContent = status.available ? "Present · Shared core connected" : "Present · Backend offline";
    node.classList.toggle("online", status.available);
  } catch {
    node.textContent = "HLNA Core unavailable";
  }
}
document.querySelector("#desktop")?.addEventListener("click", () => {
  void invoke("show_surface", { target: "main" });
});
document.querySelector("#hide")?.addEventListener("click", () => {
  void invoke("hide_self");
});
void refresh();
