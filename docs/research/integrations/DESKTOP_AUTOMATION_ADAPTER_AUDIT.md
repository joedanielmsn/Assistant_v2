# Desktop Automation Adapter Audit

**Status:** Architecture research; not a foundation selection  
**Updated:** 29 November 2026  
**Platform order:** Windows first; CachyOS KDE Wayland next

## 1. Main finding

A single generic cross-platform desktop-control library is unlikely to provide full, equally reliable access on Windows and native Wayland. A better design is one **HLNA-owned typed action contract** with OS-specific adapters:

- Windows: Microsoft UI Automation (UIA) first; Windows Graphics Capture for explicitly consented visual capture; synthetic mouse/keyboard only as a fallback.
- Linux KDE Wayland: XDG Desktop Portal RemoteDesktop + ScreenCast through PipeWire, with the user's desktop consent; AT-SPI accessibility tree where available; use the portal session for input/capture.
- X11/XWayland: optional native adapter where the session exposes it.
- Browser: separate browser-specific adapter (CDP/Playwright) so ordinary web actions do not require full desktop capture.

This lets the policy and audit layer remain platform-independent without pretending the OS input/capture implementations are identical.

## 2. Windows: UI Automation and Windows Graphics Capture

Microsoft UI Automation is the native accessibility framework for programmatically inspecting and interacting with most Windows UI elements. It normalizes different application frameworks behind a common element model (names, control types, patterns, values). This allows the adapter to prefer semantic actions such as Invoke, SetValue, Select and Expand rather than coordinate clicks.

Primary references:
- https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-uiautomationoverview
- https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture
- https://github.com/microsoft/WinAppCli (MIT; Public Preview)

Windows Graphics Capture supports display/window frame capture after the user selects a target through secure system UI. Windows displays a yellow border around actively captured content. Microsoft's documentation cautions against heavy processing in the frame-arrival UI callback. HLNA should use capture only during an explicit visual-awareness session, process frames off the UI thread, and stop the capture session immediately when paused/stopped.

Proposed Windows adapter order:
1. UIA element tree + accessible control patterns.
2. UIA value/text reads and non-injecting element actions.
3. Windows Graphics Capture for visual context only when explicitly requested/authorized.
4. Targeted SendInput fallback for controls that cannot be reached semantically; serialize it through a desktop-action coordinator and require the HLNA broker's approval.

WinApp CLI is a useful MIT-licensed Windows UIA reference and potentially a developer verification harness, but it is a public-preview command-line tool, not a proven runtime dependency for HLNA. Its own documentation distinguishes semantic UIA pattern calls from real input injection and notes that injection requires an unlocked interactive desktop.

## 3. Linux KDE Wayland: XDG Desktop Portal

Wayland intentionally does not expose unrestricted global screen/input access to arbitrary applications. The correct path is the XDG Desktop Portal, not an X11-only library pretending to control native Wayland.

Official RemoteDesktop portal documentation:
- https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.RemoteDesktop.html

The portal session lifecycle creates a session, selects pointer/keyboard devices and calls Start; Start presents a system permission dialog and returns the devices granted. The same RemoteDesktop session can be combined with ScreenCast to receive screen frames through PipeWire. EIS/libei is the recommended input event path; D-Bus Notify methods are an alternative. This is an OS-owned user consent boundary.

ArchWiki's current portal backend matrix lists xdg-desktop-portal-kde as supporting both RemoteDesktop and ScreenCast on KDE Plasma:
- https://wiki.archlinux.org/title/Xdg-desktop-portal

### Reusable Rust implementation: lamco-portal

- Source: https://github.com/lamco-admin/lamco-wayland/tree/master/crates/lamco-portal
- Crate: https://crates.io/crates/lamco-portal
- Inspected version: 0.5.4
- License: MIT OR Apache-2.0 (inherited from workspace)
- Rust 1.89 minimum for this crate.
- Wraps XDG RemoteDesktop, ScreenCast and Clipboard using ashpd/zbus/Tokio.
- Provides session handles, PipeWire file descriptor/stream metadata, pointer/keyboard events, clipboard bridge, typed permission errors and persistent session token support.
- README explicitly lists KDE Plasma, GNOME and Sway portal backends and requires xdg-desktop-portal + the compositor's backend + PipeWire.

This is a strong candidate to reuse as the Linux Wayland adapter rather than writing D-Bus/portal/PipeWire integration from scratch. It is not a complete desktop agent or security broker. HLNA must still:
- request only the capabilities needed for the current session;
- make consent and active capture/control state visible in HLNA;
- close the portal session on pause/stop/app exit;
- treat persisted OS permission as permission to establish a channel, not blanket authorization for every model-requested action;
- gate each typed action through the HLNA broker;
- test the exact CachyOS + KDE Plasma + portal + PipeWire versions.

The separate xdg-desktop-portal-generic project (MIT OR Apache-2.0) is a portal backend implementation for compositors that lack one; it should not be bundled or installed on KDE merely because it exists. KDE already provides its own backend.

## 4. Cross-platform crate: computer-use-rs

- Docs: https://docs.rs/computer-use-rs/latest/computer_use/
- Inspected docs version: 0.3.3.
- Provides a common Rust API for app/window listing, accessibility-tree capture, screenshots and semantic/input actions.
- Windows: UI Automation tree, PrintWindow/GDI capture, window messages or SendInput.
- Linux X11: AT-SPI over D-Bus, X11 image capture and AT-SPI device events.
- Crucial limitation: on Wayland, it documents accessibility trees/actions but no screenshots; synthetic input only reaches X11/XWayland apps. It therefore does not solve native Wayland screen capture or global input by itself.

Potential role: investigate as a common semantic UIA/AT-SPI API, especially for Windows and X11. Do not use it as the sole Linux Wayland backend. Pair with a portal implementation if it passes code, license, maintenance and real KDE tests.

## 5. Existing candidate impact

- **LaRuche:** already uses uiautomation on Windows and enigo + xcap behind a common Rust computer tool. The inspected dependency comments describe native Linux GUI support in terms that do not establish full native Wayland support. Its current desktop permission design still requires the security-core replacement documented in the candidate audit. Potentially reuse the Windows UIA adapter after auditing it; replace/augment the Linux adapter with portal support.
- **Operance:** useful typed-action/risk-tier reference and Linux KDE/Wayland focus, but its current supported release target is narrow and its MCP confirm_pending human-consent boundary needs correction before direct reuse.
- **Conduit:** typed computer-action and approval patterns are useful, but it does not provide the complete native Wayland automation layer HLNA needs.
- **Microsoft WinApp CLI:** useful Windows UIA testing/reference project (MIT, Public Preview), not an all-platform foundation.
- **lamco-portal:** the most promising newly found reusable piece for native KDE Wayland screen capture and input.

## 6. HLNA-owned common action contract

Keep the common schema small and explicit. The OS adapter should report capabilities and outcomes, not decide authorization.

Suggested action families:
- ListWindows, InspectWindow, QueryAccessibleElements
- ReadElementValue, InvokeElement, SetElementValue, SelectElement
- CaptureWindow, CaptureDisplay (session-scoped and opt-in)
- PointerMove, PointerClick, Scroll, TypeText, PressKey
- ReadClipboard, WriteClipboard (separate permissions)

Every action carries a target identity, typed arguments, capability/risk metadata, origin/task ID, and a stable canonical argument digest. The HLNA broker evaluates the action before the adapter executes it. Approval is bound to the exact action, target, argument digest and session/task scope. Unknown action types are denied. A model, helper agent, browser page, script or MCP client must never be able to mark its own action approved.

Prefer semantic element operations to global input. Coordinate-based operations must bind to a fresh observation and target/window identity; stale observations should fail closed. Actions that change data or communicate externally should use separate risk classes from local navigation/inspection.

## 7. Performance and gaming requirements

- No screen capture session unless a user explicitly invokes a screen-aware task or enables a clearly visible session.
- No continuous full-screen frame loop as a default background service.
- Capture only the required window/display and only at the rate needed for the current task; release PipeWire/GraphicsCapture resources immediately on stop.
- Run image resizing/OCR/vision preprocessing off the UI thread and at reduced resolution where sufficient.
- Prefer UIA/AT-SPI queries and control patterns for text and state; these can avoid full-screen image capture.
- Provide a visible global pause/stop control; physical user input should interrupt automation promptly.
- Add a gaming/performance mode that suspends screen awareness, background OCR, proactive tasks and nonessential indexing.
- Benchmark capture disabled vs active and compare game frame-time/CPU/GPU impact; do not claim zero impact without measurement.

## 8. Current conclusion

The shared-schema + native-adapter architecture is now more credible:
- Windows UIA can cover many semantic actions without screenshots or synthetic input.
- Windows Graphics Capture offers user-selected, visibly indicated visual capture.
- KDE Wayland can use its existing XDG RemoteDesktop/ScreenCast portal and PipeWire with explicit user consent.
- A Rust crate (lamco-portal) can materially reduce the amount of custom Wayland plumbing.

This resolves a major architecture uncertainty, but does not select a foundation. The next proof points are: test lamco-portal on the exact CachyOS/KDE setup; evaluate Windows UIA coverage and process behavior; and measure the overhead of portal/visual sessions only when active.


## 9. Additional lamco-portal review — defaults and test maturity

A deeper pass through the current source found several important configuration and validation details:

- lamco-portal 0.5.4 defaults to PersistMode::ExplicitlyRevoked, i.e. portal permissions may remain remembered until explicitly revoked. It also defaults to keyboard + pointer input, monitor + window sources and multiple-source selection. HLNA must **not** inherit these broad defaults.
- Recommended HLNA policy: use PersistMode::Application by default for a session scoped to the running HLNA process (or DoNot for especially sensitive sessions); offer longer persistence only as a separate explicit user choice. Visual-only sessions should use ScreenCast without requesting keyboard/pointer input. A control session should request only the required pointer/keyboard devices. Clipboard should be separate and opt-in. Do not request touchscreen or all monitors unless needed.
- PortalSessionHandle documentation says dropping the handle closes the portal session and stops all streams. This is a useful lifecycle contract; HLNA should own the handle in a single session manager and drop it on pause/stop/exit.
- Workspace CI runs cargo test across all features on Ubuntu and includes clippy, formatting, docs, MSRV and cargo-deny. However, the portal manager's live D-Bus creation test is marked ignored, and CI does not exercise a real interactive KDE portal dialog or end-to-end PipeWire stream on CachyOS. Treat CI as compile/unit evidence, not desktop integration proof.
- The latest inspected lamco-wayland source commit (26 Nov 2026, 51b84663e7c47dafa9105c0656fb7f8fb4f641ab) moved PipeWire capture processing off the real-time callback thread after a measured scheduling failure under rtkit on Fedora/KWin. This is relevant evidence that the capture pipeline has nontrivial real-time/threading concerns and is actively being hardened. Use a published compatible crate version or pin a reviewed commit; do not blindly depend on an unreviewed moving main branch.
- A one-shot XDG Screenshot portal wrapper (ashpd has a screenshot module) may be simpler than opening a long-running PipeWire ScreenCast session for an explicitly user-triggered screenshot. But the KDE screenshot portal has had reports of screenshots occurring without a confirmation prompt, so do not treat Screenshot portal invocation as an OS-level consent gate. Keep it strictly user-triggered and visibly reflected in HLNA. For ongoing visual awareness, use a ScreenCast session with clear active-state controls and explicit start/stop handling.

References:
- https://github.com/lamco-admin/lamco-wayland/commit/51b84663e7c47dafa9105c0656fb7f8fb4f641ab
- https://docs.rs/ashpd/latest/ashpd/desktop/screenshot/index.html
- https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.Screenshot.html
- https://mail-archive.com/kde-bugs-dist%40kde.org/msg990890.html

This reinforces the main rule: portal permission grants establish an OS channel; HLNA's own broker still decides whether each individual action is allowed.
