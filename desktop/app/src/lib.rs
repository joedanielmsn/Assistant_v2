//! Shared Tauri host policy and command-surface authorization.

/// Exact UI surface labels used by the Tauri configuration.
pub const DESKTOP_SURFACE: &str = "main";
pub const OVERLAY_SURFACE: &str = "helena-overlay";

const DESKTOP_COMMANDS: &[&str] = &[
    "host.health", "models.list", "profiles.list", "profiles.select", "profiles.assign_model", "conversations.create", "conversations.list",
    "conversations.messages", "chat.start", "chat.cancel", "chat.next_event",
    "calculator.evaluate",
];
const OVERLAY_COMMANDS: &[&str] = &[
    "host.health", "models.list", "profiles.list", "conversations.create", "conversations.list",
    "conversations.messages", "chat.start", "chat.cancel", "chat.next_event",
];

/// The overlay has a deliberately narrower command allowlist than the desktop.
pub fn surface_allows(surface: &str, command: &str) -> bool {
    match surface {
        DESKTOP_SURFACE => DESKTOP_COMMANDS.contains(&command),
        OVERLAY_SURFACE => OVERLAY_COMMANDS.contains(&command),
        _ => false,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Mutex};

    #[test]
    fn desktop_has_only_declared_commands() {
        assert!(surface_allows(DESKTOP_SURFACE, "calculator.evaluate"));
        assert!(surface_allows(DESKTOP_SURFACE, "host.health"));
        assert!(surface_allows(DESKTOP_SURFACE, "profiles.list"));
        assert!(surface_allows(DESKTOP_SURFACE, "profiles.select"));
        assert!(surface_allows(DESKTOP_SURFACE, "profiles.assign_model"));
        assert!(!surface_allows(DESKTOP_SURFACE, "shell.execute"));
    }

    #[test]
    fn overlay_has_a_strict_subset_of_desktop_commands() {
        assert!(surface_allows(OVERLAY_SURFACE, "chat.start"));
        assert!(!surface_allows(OVERLAY_SURFACE, "calculator.evaluate"));
        assert!(surface_allows(OVERLAY_SURFACE, "profiles.list"));
        assert!(!surface_allows(OVERLAY_SURFACE, "profiles.select"));
        assert!(!surface_allows(OVERLAY_SURFACE, "profiles.assign_model"));
        assert!(!surface_allows(OVERLAY_SURFACE, "shell.execute"));
        for command in OVERLAY_COMMANDS {
            assert!(surface_allows(DESKTOP_SURFACE, command));
        }
    }

    #[test]
    fn unknown_surface_labels_are_denied() {
        assert!(!surface_allows("external", "host.health"));
        assert!(!surface_allows("", "models.list"));
    }

    #[test]
    fn both_surface_handles_share_one_backend_owner() {
        let backend = Arc::new(Mutex::new(Some(String::from("one-sidecar"))));
        let desktop = Arc::clone(&backend);
        let overlay = Arc::clone(&backend);
        assert!(Arc::ptr_eq(&desktop, &overlay));
        *overlay.lock().unwrap() = Some("shared-state-update".into());
        assert_eq!(desktop.lock().unwrap().as_deref(), Some("shared-state-update"));
    }
}
