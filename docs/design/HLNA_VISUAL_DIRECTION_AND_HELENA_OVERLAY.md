# HLNA Visual Direction and Helena Overlay

**Status:** user-approved visual reference direction; implementation details remain to be designed.

## Reference

The user selected the supplied image titled **HLNA Neon Space Assistant Interface** as a preferred visual direction and specifically approved its Helena holographic figure as the reference for the always-on overlay.

The image is a concept reference, not a statement that every depicted feature is implemented or approved. In particular, its "Listening is on" indicator and always-on toggle must not be interpreted as permission to activate microphone capture or background listening.

## Visual language

- Deep-space / cosmic environment with layered planets, orbital forms, stars and atmospheric light.
- Translucent glass-like panels with clear separation and readable contrast.
- Cyan and electric blue as the dominant interface illumination.
- Violet/purple and restrained warm amber as secondary accents.
- Fine luminous borders, soft glow and depth; avoid making every surface equally bright.
- Polished, calm, immersive and approachable. The interface must remain legible and usable, not sacrifice clarity for effects.
- Keep motion purposeful and restrained; respect reduced-motion preferences and provide a low-effects mode where appropriate.

## Desktop composition reference

The concept's three-part composition is a useful starting point, not a fixed layout mandate:

1. **Navigation rail:** clear destinations for Chat, Memory, Skills, Activity and Settings, with system status separated from navigation.
2. **Primary workspace:** conversation history and composer receive the largest share of space; controls remain discoverable and keyboard accessible.
3. **Helena presence area:** a dedicated visual area for Helena's avatar and current presence state. It should be collapsible or adaptable on smaller windows so the chat workspace is not squeezed.

The exact information architecture and responsive behaviour remain HLNA design work.

## Helena visual identity and overlay

- Use the supplied holographic, human-like energy figure as the art-direction reference for Helena, rather than replacing her with a generic chatbot icon.
- Treat the figure as an avatar/visual presence, not as a claim that the system has human perception or independent awareness.
- Design a distinct compact always-available overlay surface that can be moved, resized, hidden and reopened. It shares the same backend state as the desktop app.
- Plan expressive visual states such as idle, thinking, speaking, working, waiting for approval, paused and unavailable. State changes must be driven by real backend events; do not imply activity that is not occurring.
- The avatar may use subtle, efficient animation (for example, light, particle and silhouette movement) with static fallbacks. Avoid requiring continuous expensive rendering or a dedicated GPU.
- Overlay visibility, animation intensity and any future microphone/listening capability must have separate, explicit controls.
- Microphone capture must remain off until a separately designed, explicit permission and user action enables it. Provide a clear active indicator and immediate stop control if voice features are later implemented.

## Engineering and accessibility constraints

- Keep the UI first-party and HLNA-owned; do not adopt another assistant's renderer or design system.
- Preserve the current Tauri host, IPC contracts, backend state and SQLite authority. Do not imply that a visual mockup requires a framework migration.
- Use layered backgrounds and effects progressively; offer reduced effects for integrated graphics, battery use and accessibility.
- Maintain readable text contrast, focus visibility, keyboard navigation, semantic controls, scalable text and reduced-motion support.
- Do not encode status by colour alone; pair colour with text or iconography.
- Measure packaged startup, idle CPU/GPU use, memory and overlay responsiveness on the target Windows laptop before enabling high-cost effects by default.

## Scope boundary

This document records visual direction only. It does not approve always-on microphone access, speech recognition, camera access, screen capture, wake-word detection, or any other background sensing. Those require separate product, privacy, permission and resource decisions.

## Acceptance criteria

1. HLNA's visual system is original and controlled within this repository.
2. The desktop remains usable and legible with effects reduced or disabled.
3. Helena's overlay is a separate, controllable surface sharing authoritative backend state.
4. Avatar animation is event-driven and resource-bounded, with a static fallback.
5. No listening or capture state is shown unless the corresponding capability is actually active and authorized.
6. The design scales from full desktop layout to compact overlay without losing essential controls.
