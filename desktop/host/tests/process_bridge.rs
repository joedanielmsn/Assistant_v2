use hlna_desktop_bridge::{SidecarClient, MAX_FRAME_BYTES};
use serde_json::json;
use std::{
    fs,
    path::PathBuf,
    ffi::OsString,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

fn fixture() -> &'static str {
    env!("CARGO_BIN_EXE_sidecar-fixture")
}

fn temp_dir(label: &str) -> PathBuf {
    let nonce = SystemTime::now().duration_since(UNIX_EPOCH).expect("clock").as_nanos();
    let path = std::env::temp_dir().join(format!("hlna-bridge-{label}-{}-{nonce}", std::process::id()));
    fs::create_dir_all(&path).expect("create temp dir");
    path
}

#[test]
fn starts_sidecar_and_matches_request_response_ids() {
    let data = temp_dir("roundtrip");
    let mut client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    let response = client.request("calculator.evaluate", json!({"expression":"1+1"}), Duration::from_secs(3)).expect("request");
    assert_eq!(response["request_id"], "rust-1");
    assert_eq!(response["ok"], true);
    assert_eq!(response["result"]["echo"]["expression"], "1+1");
    assert!(!client.shutdown(Duration::from_secs(2)).expect("graceful shutdown"));
    let _ = fs::remove_dir_all(data);
}

#[test]
fn rejects_wrong_protocol_handshake() {
    let data = temp_dir("bad-handshake");
    assert!(SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).is_err());
    let _ = fs::remove_dir_all(data);
}

#[test]
fn rejects_startup_timeout() {
    let data = temp_dir("slow-ready");
    assert!(SidecarClient::spawn(fixture(), &data, Duration::from_millis(50)).is_err());
    let _ = fs::remove_dir_all(data);
}

#[test]
fn terminates_child_when_response_times_out() {
    let data = temp_dir("timeout");
    let mut client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    assert!(client.request("hang", json!({}), Duration::from_millis(50)).is_err());
    assert!(client.request("after-timeout", json!({}), Duration::from_secs(1)).is_err());
    let _ = fs::remove_dir_all(data);
}

#[test]
fn reports_unexpected_child_exit() {
    let data = temp_dir("crash");
    let mut client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    assert!(client.request("crash", json!({}), Duration::from_secs(3)).is_err());
    let _ = fs::remove_dir_all(data);
}

#[test]
fn force_terminates_child_that_ignores_eof() {
    let data = temp_dir("hang-on-exit");
    let client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    assert!(client.shutdown(Duration::from_millis(50)).expect("forced shutdown"));
    let _ = fs::remove_dir_all(data);
}

#[test]
fn rejects_oversized_sidecar_output() {
    let data = temp_dir("oversized-handshake");
    let mut client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    assert!(client.request("after-oversized-frame", json!({}), Duration::from_secs(1)).is_err());
    let _ = fs::remove_dir_all(data);
}

#[test]
fn enforces_outbound_frame_limit_before_writing() {
    let data = temp_dir("oversized-outbound");
    let mut client = SidecarClient::spawn(fixture(), &data, Duration::from_secs(3)).expect("spawn");
    let payload = json!({"text":"x".repeat(MAX_FRAME_BYTES)});
    assert!(client.request("large", payload, Duration::from_secs(1)).is_err());
    assert!(!client.shutdown(Duration::from_secs(2)).expect("shutdown"));
    let _ = fs::remove_dir_all(data);
}

#[test]
fn spawn_with_args_passes_only_trusted_host_arguments() {
    let data = temp_dir("fixed-args");
    let args = vec![
        OsString::from("--fixture-mode"),
        OsString::from("argument-proof"),
    ];
    let client = SidecarClient::spawn_with_args(
        fixture(),
        &args,
        &data,
        Duration::from_secs(3),
    ).expect("spawn with host arguments");
    assert!(!client.shutdown(Duration::from_secs(2)).expect("shutdown"));
    let _ = fs::remove_dir_all(data);
}

#[cfg(windows)]
#[test]
fn packaged_python_runtime_round_trips_through_rust_bridge() {
    let executable = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../app/resources/python/python.exe");
    if !executable.is_file() {
        eprintln!("Skipping packaged Python runtime test: staging output is absent");
        return;
    }

    let data = temp_dir("packaged-runtime Ω");
    let args = vec![
        OsString::from("-I"),
        OsString::from("-S"),
        OsString::from("-B"),
        OsString::from("-m"),
        OsString::from("hlna.app.sidecar"),
    ];
    let mut client = SidecarClient::spawn_with_args(
        &executable,
        &args,
        &data,
        Duration::from_secs(15),
    ).expect("start packaged Python runtime");

    let created = client.request(
        "conversations.create",
        json!({"title":"Packaged runtime integration"}),
        Duration::from_secs(10),
    ).expect("create conversation");
    assert_eq!(created["ok"], true);
    assert_eq!(created["result"]["title"], "Packaged runtime integration");

    let listed = client.request(
        "conversations.list",
        json!({"limit":10}),
        Duration::from_secs(5),
    ).expect("list conversations");
    assert_eq!(listed["ok"], true);
    assert_eq!(listed["result"][0]["title"], "Packaged runtime integration");

    assert!(!client.shutdown(Duration::from_secs(3)).expect("graceful runtime shutdown"));
    let _ = fs::remove_dir_all(data);
}
