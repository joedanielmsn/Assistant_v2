#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use hlna_desktop_app::{surface_allows, DESKTOP_SURFACE, OVERLAY_SURFACE};
use hlna_desktop_bridge::SidecarClient;
use serde::Serialize;
use serde_json::Value;
use std::{ffi::OsString, path::PathBuf, sync::{Arc, Mutex}, time::Duration};
use tauri::{
    menu::{Menu, MenuItem},
    tray::TrayIconBuilder,
    AppHandle, Emitter, Manager, State, WebviewWindow, WindowEvent,
};

struct HostState {
    sidecar: Arc<Mutex<Option<SidecarClient>>>,
    detail: Arc<Mutex<String>>,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct BackendStatus { available: bool, detail: String }

fn sidecar_executable(resource_dir: PathBuf) -> PathBuf {
    if cfg!(target_os = "windows") {
        resource_dir.join("resources").join("python").join("python.exe")
    } else {
        resource_dir.join("binaries").join("hlna-sidecar-unsupported")
    }
}

fn show_window_by_label(app: &AppHandle, label: &str) -> Result<(), String> {
    let window = app.get_webview_window(label)
        .ok_or_else(|| format!("window '{label}' is not available"))?;
    window.show().map_err(|error| error.to_string())?;
    window.set_focus().map_err(|error| error.to_string())?;
    Ok(())
}

fn shutdown_backend(app: &AppHandle) {
    if let Some(state) = app.try_state::<HostState>() {
        if let Ok(mut guard) = state.sidecar.lock() {
            if let Some(sidecar) = guard.take() {
                let _ = sidecar.shutdown(Duration::from_secs(2));
            }
        }
        if let Ok(mut detail) = state.detail.lock() {
            *detail = "HLNA has shut down".into();
        }
    }
}
fn request_quit(app: &AppHandle) {
    shutdown_backend(app);
    app.exit(0);
}

#[tauri::command]
fn backend_status(window: WebviewWindow, state: State<'_, HostState>) -> Result<BackendStatus, String> {
    if window.label() != DESKTOP_SURFACE && window.label() != OVERLAY_SURFACE {
        return Err("unknown HLNA surface".into());
    }
    let available = state.sidecar.lock()
        .map_err(|_| "backend state is unavailable".to_string())?
        .is_some();
    let detail = state.detail.lock()
        .map_err(|_| "backend status is unavailable".to_string())?
        .clone();
    Ok(BackendStatus { available, detail })
}

#[tauri::command]
async fn host_request(
    window: WebviewWindow,
    app: AppHandle,
    state: State<'_, HostState>,
    command: String,
    payload: Value,
) -> Result<Value, String> {
    if !surface_allows(window.label(), &command) {
        return Err("this HLNA surface is not permitted to invoke that command".into());
    }
    if !payload.is_object() {
        return Err("command payload must be a JSON object".into());
    }
    let sidecar_state = Arc::clone(&state.sidecar);
    let status_state = Arc::clone(&state.detail);
    let event_app = app.clone();
    let event_command = command.clone();
    tauri::async_runtime::spawn_blocking(move || {
        let mut guard = sidecar_state.lock()
            .map_err(|_| "backend state is unavailable".to_string())?;
        let response_result = {
            let sidecar = guard.as_mut().ok_or_else(|| {
                status_state.lock()
                    .map(|detail| detail.clone())
                    .unwrap_or_else(|_| "backend state is unavailable".into())
            })?;
            sidecar.request(&command, payload, Duration::from_secs(27))
        };
        let response = match response_result {
            Ok(response) => response,
            Err(error) => {
                guard.take();
                if let Ok(mut detail) = status_state.lock() {
                    *detail = format!("HLNA sidecar stopped: {error}");
                }
                return Err(error.to_string());
            }
        };
        if response.get("ok").and_then(Value::as_bool) != Some(true) {
            return Err(response.get("error")
                .and_then(|value| value.get("message"))
                .and_then(Value::as_str)
                .unwrap_or("HLNA backend rejected the request").to_string());
        }
        let result = response.get("result").cloned()
            .ok_or_else(|| "HLNA backend returned no result".to_string())?;
        if event_command == "chat.start" {
            let _ = event_app.emit("hlna://chat-started", result.clone());
        } else if event_command == "chat.next_event" {
            let _ = event_app.emit("hlna://chat-event", result.clone());
        } else if event_command == "profiles.select" || event_command == "profiles.assign_model" {
            let _ = event_app.emit("hlna://profile-changed", result.clone());
        }
        Ok(result)
    })
    .await
    .map_err(|error| format!("backend worker failed: {error}"))?
}

#[tauri::command]
fn show_surface(window: WebviewWindow, app: AppHandle, target: String) -> Result<(), String> {
    if window.label() != DESKTOP_SURFACE && window.label() != OVERLAY_SURFACE {
        return Err("unknown HLNA surface".into());
    }
    if target != DESKTOP_SURFACE && target != OVERLAY_SURFACE {
        return Err("unknown HLNA surface target".into());
    }
    show_window_by_label(&app, &target)
}
#[tauri::command]
fn hide_self(window: WebviewWindow) -> Result<(), String> {
    if window.label() != DESKTOP_SURFACE && window.label() != OVERLAY_SURFACE {
        return Err("unknown HLNA surface".into());
    }
    window.hide().map_err(|error| error.to_string())
}

fn install_tray(app: &tauri::App) -> tauri::Result<()> {
    let open_desktop = MenuItem::with_id(app, "open-desktop", "Open HLNA Desktop", true, None::<&str>)?;
    let show_overlay = MenuItem::with_id(app, "show-overlay", "Show Helena Overlay", true, None::<&str>)?;
    let hide_overlay = MenuItem::with_id(app, "hide-overlay", "Hide Helena Overlay", true, None::<&str>)?;
    let quit = MenuItem::with_id(app, "quit", "Quit HLNA", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&open_desktop, &show_overlay, &hide_overlay, &quit])?;

    let builder = TrayIconBuilder::new().menu(&menu).tooltip("HLNA").show_menu_on_left_click(true);
    let builder = if let Some(icon) = app.default_window_icon() {
        builder.icon(icon.clone())
    } else {
        builder
    };
    builder.on_menu_event(|app, event| {
        if event.id() == "open-desktop" {
            let _ = show_window_by_label(app, DESKTOP_SURFACE);
        } else if event.id() == "show-overlay" {
            let _ = show_window_by_label(app, OVERLAY_SURFACE);
        } else if event.id() == "hide-overlay" {
            if let Some(window) = app.get_webview_window(OVERLAY_SURFACE) {
                let _ = window.hide();
            }
        } else if event.id() == "quit" {
            request_quit(app);
        }
    }).build(app)?;
    Ok(())
}

fn main() {
    let app = tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![backend_status, host_request, show_surface, hide_self])
        .setup(|app| {
            let app_data = app.path().app_data_dir()?;
            std::fs::create_dir_all(&app_data)?;
            let executable = sidecar_executable(app.path().resource_dir()?);
            let (sidecar, detail) = if executable.is_file() {
                let arguments = vec![
                    OsString::from("-I"),
                    OsString::from("-S"),
                    OsString::from("-B"),
                    OsString::from("-m"),
                    OsString::from("hlna.app.sidecar"),
                ];
                match SidecarClient::spawn_with_args(
                    &executable,
                    &arguments,
                    app_data,
                    Duration::from_secs(12),
                ) {
                    Ok(client) => (Some(client), "Shared HLNA backend is connected".to_string()),
                    Err(error) => (None, format!("Could not start the packaged HLNA runtime: {error}")),
                }
            } else {
                (None, format!(
                    "HLNA sidecar is not packaged yet (expected {}). The desktop shell can run, but backend features remain offline.",
                    executable.display()
                ))
            };
            app.manage(HostState {
                sidecar: Arc::new(Mutex::new(sidecar)),
                detail: Arc::new(Mutex::new(detail)),
            });
            install_tray(app)?;
            Ok(())
        })
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                api.prevent_close();
                let _ = window.hide();
            }
        })
        .build(tauri::generate_context!())
        .expect("failed to build HLNA desktop host");
    app.run(|handle, event| {
        if let tauri::RunEvent::Exit = event {
            shutdown_backend(handle);
        }
    });
}
