# Dual-surface chat and stream presentation

**Status:** first interactive desktop chat and overlay event mirror implemented in the 3 December 2026 UI integration batch.

## Shared ownership

The Tauri process owns one SidecarClient and one Python HostRuntime. Both WebViews invoke the same Rust host_request command; the caller's Tauri window label is checked against the per-surface command allowlist before the request reaches the sidecar. The sidecar owns conversation persistence and the background chat stream registry.

The desktop window is the primary stream consumer. It starts a stream with chat.start, then polls chat.next_event with short bounded waits. After a successful event response, the Rust host emits the event on the app-local hlna://chat-event channel. The overlay subscribes to that channel to mirror assistant output and speaking state. The overlay does not create a second sidecar or consume a second copy of the Python stream.

## UI behavior

- Desktop loads local Ollama models and recent conversations, creates a conversation when none exists, loads persisted messages, and supports sending and cancelling a response.
- The sidebar renders the 30 most recently active conversations. Selecting an item loads its persisted messages; selection is disabled while a response is streaming to avoid switching the active transcript mid-stream.
- The recent-conversation list refreshes after new conversations and completed responses.
- Message content is inserted as text, not interpreted as HTML.
- If starting a message fails, the desktop restores the unsent draft instead of silently discarding it.
- Overlay remains a separate compact, always-on-top Tauri window. Its top strip is a drag region; Hide and Open Desktop remain explicit actions.
- Overlay animation follows actual assistant delta events, not a microphone or inferred listening state.
- Microphone and listening remain off. No speech synthesis is implied by the visual speaking indicator.
- Reduced-motion and reduced-transparency CSS fallbacks remain in place.

## Boundaries and known limitations

- Only the desktop is currently the primary stream poller. The overlay mirrors the stream events emitted by that consumer; independent overlay chat composition and stream ownership are not part of this slice.
- The overlay's current orbital is a temporary visual placeholder, not the canonical ARK “The One Who Waits” asset. Do not treat it as an approved character likeness.
- The desktop chat displays plain text safely; rich Markdown rendering, attachments, voice output, memory UI and settings UI are future work.
- Chat depends on a reachable local Ollama service and at least one installed model. The Python sidecar being online does not guarantee Ollama availability.
- App-local events are presentation notifications only. The SQLite conversation store remains the source of truth for persisted messages.
- The shared Rust bridge serializes sidecar requests. Keep event polling waits bounded and avoid adding concurrent sidecar access outside the existing mutex.
- This is a code/CI milestone, not proof of successful installation or runtime behavior on the user's Windows machine.

## Validation targets

- Vite production build and Tauri application check on Windows and Ubuntu CI.
- Rust host policy tests continue to verify per-window command allowlists.
- Windows installer build must package the embedded runtime resources.
- Local Windows acceptance must verify sending a message through Ollama, observing the same response in the overlay, cancelling a response, hiding/reopening either surface, and dragging the overlay.
- The desktop model selector is locked while a response is active; a model change can only affect the next turn. This avoids implying that changing the picker can switch the model underneath an in-flight stream.
