//! Test-only child process that implements the JSONL sidecar envelope.
use serde_json::{json, Value};
use std::{
    env,
    io::{self, BufRead, Write},
    thread,
    time::Duration,
};

fn main() {
    let mut args = env::args_os().skip(1);
    let mut mode = String::new();
    while let Some(argument) = args.next() {
        if argument == "--fixture-mode" {
            mode.push_str(&args.next().expect("fixture mode").to_string_lossy());
        } else if argument == "--data-dir" {
            let data_dir = args.next().expect("data directory");
            mode.push_str(&data_dir.to_string_lossy());
            break;
        } else {
            panic!("unexpected fixture argument: {argument:?}");
        }
    }

    if mode.contains("slow-ready") {
        thread::sleep(Duration::from_secs(2));
    }
    if mode.contains("bad-handshake") {
        println!(r#"{{"kind":"ready","protocol_version":99}}"#);
        return;
    }
    println!(r#"{{"kind":"ready","protocol_version":1}}"#);
    io::stdout().flush().expect("flush readiness");

    if mode.contains("oversized-handshake") {
        print!("{}", "x".repeat(1024 * 1024 + 1));
        io::stdout().flush().expect("flush oversized frame");
        return;
    }

    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let request: Value = serde_json::from_str(&line.expect("read request")).expect("valid JSON");
        let command = request.get("command").and_then(Value::as_str).unwrap_or_default();
        if command == "crash" {
            std::process::exit(17);
        }
        if command == "hang" {
            thread::sleep(Duration::from_secs(30));
        }
        let response = json!({
            "contract_version": 1,
            "request_id": request.get("request_id").and_then(Value::as_str).unwrap_or("missing"),
            "ok": true,
            "result": {"echo": request.get("payload").cloned().unwrap_or(Value::Null)}
        });
        println!("{response}");
        io::stdout().flush().expect("flush response");
    }
    if mode.contains("hang-on-exit") {
        thread::sleep(Duration::from_secs(30));
    }
}
