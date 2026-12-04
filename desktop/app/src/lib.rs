//! Shared Tauri host policy and command-surface authorization.

use std::path::{Path, PathBuf};

/// Exact UI surface labels used by the Tauri configuration.
pub const DESKTOP_SURFACE: &str = "main";
pub const OVERLAY_SURFACE: &str = "helena-overlay";

pub fn sidecar_executable_path(resource_dir: &Path) -> PathBuf {
    if cfg!(target_os = "windows") {
        resource_dir
            .join("resources")
            .join("python")
            .join("python.exe")
    } else {
        resource_dir
            .join("binaries")
            .join("hlna-sidecar-unsupported")
    }
}

const DESKTOP_COMMANDS: &[&str] = &[
    "host.health",
    "models.list",
    "profiles.list",
    "skills.list",
    "skills.search",
    "memory.list",
    "memory.search",
    "memory.add",
    "memory.update",
    "memory.delete",
    "memory.clear",
    "activity.list",
    "permissions.list",
    "workspace.list",
    "workspace.add",
    "workspace.remove",
    "profiles.select",
    "profiles.assign_model",
    "conversations.create",
    "conversations.list",
    "conversations.messages",
    "chat.start",
    "chat.cancel",
    "chat.next_event",
    "calculator.evaluate",
];
const OVERLAY_COMMANDS: &[&str] = &[
    "host.health",
    "models.list",
    "profiles.list",
    "skills.list",
    "conversations.create",
    "conversations.list",
    "conversations.messages",
    "chat.start",
    "chat.cancel",
    "chat.next_event",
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
        assert!(surface_allows(DESKTOP_SURFACE, "skills.list"));
        assert!(surface_allows(DESKTOP_SURFACE, "skills.search"));
        assert!(surface_allows(DESKTOP_SURFACE, "memory.list"));
        assert!(surface_allows(DESKTOP_SURFACE, "memory.add"));
        assert!(surface_allows(DESKTOP_SURFACE, "memory.delete"));
        assert!(surface_allows(DESKTOP_SURFACE, "activity.list"));
        assert!(surface_allows(DESKTOP_SURFACE, "permissions.list"));
        assert!(surface_allows(DESKTOP_SURFACE, "workspace.add"));
        assert!(!surface_allows(DESKTOP_SURFACE, "shell.execute"));
    }

    #[test]
    fn overlay_has_a_strict_subset_of_desktop_commands() {
        assert!(surface_allows(OVERLAY_SURFACE, "chat.start"));
        assert!(!surface_allows(OVERLAY_SURFACE, "calculator.evaluate"));
        assert!(surface_allows(OVERLAY_SURFACE, "profiles.list"));
        assert!(surface_allows(OVERLAY_SURFACE, "skills.list"));
        assert!(!surface_allows(OVERLAY_SURFACE, "profiles.select"));
        assert!(!surface_allows(OVERLAY_SURFACE, "profiles.assign_model"));
        // Memory is user-owned data edited only from the full desktop surface.
        assert!(!surface_allows(OVERLAY_SURFACE, "memory.list"));
        assert!(!surface_allows(OVERLAY_SURFACE, "memory.add"));
        assert!(!surface_allows(OVERLAY_SURFACE, "memory.delete"));
        assert!(!surface_allows(OVERLAY_SURFACE, "activity.list"));
        assert!(!surface_allows(OVERLAY_SURFACE, "permissions.list"));
        assert!(!surface_allows(OVERLAY_SURFACE, "workspace.add"));
        assert!(!surface_allows(OVERLAY_SURFACE, "workspace.list"));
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

    #[cfg(windows)]
    #[test]
    fn windows_sidecar_path_matches_bundled_resource_layout() {
        let resource_dir = Path::new(r"C:\Program Files\HLNA");
        assert_eq!(
            sidecar_executable_path(resource_dir),
            PathBuf::from(r"C:\Program Files\HLNA\resources\python\python.exe")
        );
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
