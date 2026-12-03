# Dual desktop surfaces and Helena Overlay — product and architecture requirements

**Status:** User-approved direction; implementation pending.  
**Date:** 3 December 2026  
**Repository:** joedanielmsn/Assistant_v2

## 1. Product decision

HLNA consists of two separate desktop experiences backed by one shared assistant core. The desktop chat application and Helena's always-on overlay are not two panels or modes inside the same window. They have independent window lifecycles and can be used separately.

## 2. Surface responsibilities

### HLNA Desktop

The full desktop workspace:
- Chat and conversation history.
- Memory inspection and management.
- Skills, tools, missions/tasks and activity.
- Model/provider selection and status.
- Settings, privacy controls and permission center.
- Detailed outputs and longer-running workflows.

### Helena Overlay

A compact desktop companion:
- Separate, independently launchable window.
- Always-on-top option, with independent show/hide/close controls.
- Movable by dragging and resizable, with remembered position and size.
- Compact interaction affordance; expand a small chat/input surface on interaction.
- Quick actions and voice interaction only through the shared permission broker.
- Natural idle animation and speech-synchronised gestures/expressions.
- Adjustable animation intensity and an option to pause animation.
- Click-through/pass-through mode so it can stay visible without blocking underlying work.
- Clear controls for hide, pause/mute and opening HLNA Desktop.

The overlay should remain available when HLNA Desktop is closed. Closing the overlay must not close HLNA Desktop. App-wide exit is a separate explicit action.

## 3. Shared HLNA Core

Both surfaces use one canonical backend and one set of user data:
- One model/provider supervisor and shared active model sessions.
- One agent/runtime execution path.
- Shared conversations, messages and stream/task state.
- Shared memory and SQLite data.
- Shared tools, skills and mission state.
- Shared settings, privacy choices and permission broker.
- One audit/activity history.

Do not create a second Python sidecar, model instance, database or agent loop per surface. Both windows communicate with the trusted Rust host through narrow typed Tauri commands/events; Rust owns the sidecar lifecycle and routes requests to the shared host. Backend lifetime must not be tied solely to the main window. If required by Tauri's lifecycle model, introduce a Rust-owned background/tray host to own the shared runtime until explicit app exit.

## 4. Visual language

The user-approved direction:
- Semi-transparent liquid-glass surfaces with a dark, atmospheric/cosmic background.
- ARK-inspired metallic neon palette: cyan/teal is the primary accent, with restrained violet, electric blue and amber.
- Refined luminous borders, layered glass, subtle glow and controlled depth; preserve readability rather than maximizing blur/transparency.
- Helena should use the intended holographic “The One Who Waits” appearance from ARK, not a generic human-like fantasy portrait.
- The full desktop and overlay share the same design language, but the overlay is visually smaller and less intrusive.

Exact avatar reference fidelity and detailed animation design remain visual-review items; do not invent canonical appearance details from an inaccurate mockup.

## 5. Interaction states

The overlay should expose understandable visual states:
- Idle/available.
- Thinking/working.
- Speaking (with synchronised gestures/expressions).
- Listening only when the user has explicitly enabled an appropriate voice mode.
- Paused/muted.
- Error/offline.

Do not imply that the microphone is active when it is not. Listening is off by default. Use a persistent, unmistakable indicator when microphone capture is active, plus immediate mute/pause. Screen awareness is a separate opt-in and must never be implied by overlay visibility.

## 6. Accessibility, privacy and performance

- Respect OS reduced-motion settings and provide an in-app animation pause/intensity control.
- Provide a high-contrast and reduced-transparency mode; text and controls must remain legible over variable backgrounds.
- Keep the overlay compact and low-resource while idle. Animate only what is needed; pause expensive effects when hidden or under resource pressure.
- Position/size persistence must handle display changes and resolution changes without leaving the overlay off-screen.
- Click-through must be explicitly reversible and must not make essential privacy controls inaccessible.
- Microphone, screen capture, voice and external network access retain independent permission gates and visible states.
- No telemetry, analytics or silent capture.

## 7. Tauri host implementation sequence

1. Create two named windows with separate configuration and lifecycle state.
2. Keep the Rust host and Python sidecar alive independently of either window's visibility/closure while another surface or task requires them.
3. Expose a minimal shared-state API and prove that updates from either window are visible in the other.
4. Apply per-window capability allowlists and caller identity checks; the overlay gets no broader backend authority.
5. Add independent show/hide/close/reopen, always-on-top, drag, resize, position persistence and click-through behavior.
6. Build the basic chat and overlay interaction surfaces.
7. Add speech/animation synchronization after the shared lifecycle and permission model is proven.
8. Measure idle CPU/RAM, active interaction overhead and gaming impact before enabling rich effects by default.

## 8. Acceptance criteria for the first dual-surface proof

- Both windows launch from one HLNA installation.
- Either window can be closed/hidden without implicitly terminating the other.
- The overlay can remain above another application while HLNA Desktop is closed.
- A conversation/model state change made in one surface is reflected in the other.
- Exactly one shared sidecar/backend is running for the application instance.
- Explicit app-wide exit closes both surfaces and reaps the sidecar.
- Overlay commands are constrained by the same broker and a narrower UI command allowlist.
- Microphone/listening and screen-awareness indicators are accurate; both are off by default.
- Reduced-motion and high-contrast/reduced-transparency modes are available.

