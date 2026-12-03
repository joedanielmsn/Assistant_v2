//! Small, transport-focused process bridge for the HLNA Python sidecar.

use serde_json::{json, Value};
use std::{
    ffi::{OsStr, OsString},
    fs,
    io::{self, BufRead, BufReader, Write},
    path::Path,
    process::{Child, ChildStdin, Command, Stdio},
    sync::mpsc::{self, Receiver, SyncSender},
    thread,
    time::{Duration, Instant},
};

pub const PROTOCOL_VERSION: u64 = 1;
pub const MAX_FRAME_BYTES: usize = 1024 * 1024;
const READER_QUEUE_CAPACITY: usize = 8;

#[derive(Debug)]
pub struct BridgeError(String);

impl std::fmt::Display for BridgeError {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(&self.0)
    }
}
impl std::error::Error for BridgeError {}
impl From<io::Error> for BridgeError {
    fn from(error: io::Error) -> Self { Self(error.to_string()) }
}

pub struct SidecarClient {
    child: Child,
    stdin: Option<ChildStdin>,
    frames: Receiver<Result<Vec<u8>, String>>,
    next_request_id: u64,
    broken: bool,
}

impl SidecarClient {
    /// The trusted host chooses the executable and data directory. Neither may
    /// be supplied by WebView content.
    pub fn spawn(
        executable: impl AsRef<OsStr>,
        data_dir: impl AsRef<Path>,
        startup_timeout: Duration,
    ) -> Result<Self, BridgeError> {
        Self::spawn_with_args(executable, &[], data_dir, startup_timeout)
    }

    /// Launch a trusted interpreter or executable with a fixed host-authored
    /// argument vector. The data directory is always appended as the final
    /// --data-dir argument; WebView input must never reach this method.
    pub fn spawn_with_args(
        executable: impl AsRef<OsStr>,
        arguments: &[OsString],
        data_dir: impl AsRef<Path>,
        startup_timeout: Duration,
    ) -> Result<Self, BridgeError> {
        fs::create_dir_all(data_dir.as_ref())
            .map_err(|error| BridgeError(format!("cannot create sidecar data directory: {error}")))?;

        let mut command = Command::new(executable);
        command.args(arguments)
            .arg("--data-dir")
            .arg(data_dir.as_ref())
            .env_remove("PYTHONHOME")
            .env_remove("PYTHONPATH")
            .env_remove("PYTHONUSERBASE")
            .env_remove("PYTHONSTARTUP")
            .env_remove("PYTHONEXECUTABLE")
            .env_remove("PYTHONINSPECT")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::inherit());
        let mut child = command
            .spawn()
            .map_err(|error| BridgeError(format!("cannot start HLNA sidecar: {error}")))?;

        let stdin = match child.stdin.take() {
            Some(value) => value,
            None => {
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeError("sidecar stdin was not piped".into()));
            }
        };
        let stdout = match child.stdout.take() {
            Some(value) => value,
            None => {
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeError("sidecar stdout was not piped".into()));
            }
        };

        let (sender, receiver) = mpsc::sync_channel(READER_QUEUE_CAPACITY);
        if let Err(error) = thread::Builder::new()
            .name("hlna-sidecar-stdout".into())
            .spawn(move || read_frames(stdout, sender))
        {
            let _ = child.kill();
            let _ = child.wait();
            return Err(BridgeError(format!("cannot start sidecar reader: {error}")));
        }

        let first_frame = match receiver.recv_timeout(startup_timeout) {
            Ok(Ok(frame)) => frame,
            Ok(Err(error)) => {
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeError(format!("sidecar failed before readiness: {error}")));
            }
            Err(error) => {
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeError(format!("sidecar readiness timeout or exit: {error}")));
            }
        };

        let ready: Value = match serde_json::from_slice(&first_frame) {
            Ok(value) => value,
            Err(error) => {
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeError(format!("invalid sidecar readiness JSON: {error}")));
            }
        };
        if ready.get("kind").and_then(Value::as_str) != Some("ready")
            || ready.get("protocol_version").and_then(Value::as_u64) != Some(PROTOCOL_VERSION)
        {
            let _ = child.kill();
            let _ = child.wait();
            return Err(BridgeError("sidecar readiness handshake mismatch".into()));
        }

        Ok(Self { child, stdin: Some(stdin), frames: receiver, next_request_id: 1, broken: false })
    }

    /// Mutable access deliberately serializes exchanges: one in-flight request
    /// per sidecar, with strict response-ID matching.
    pub fn request(
        &mut self,
        command: &str,
        payload: Value,
        timeout: Duration,
    ) -> Result<Value, BridgeError> {
        if self.broken || self.stdin.is_none() {
            return Err(BridgeError("sidecar bridge is not usable".into()));
        }
        if !payload.is_object() {
            return Err(BridgeError("IPC payload must be a JSON object".into()));
        }

        let request_id = format!("rust-{}", self.next_request_id);
        self.next_request_id = self.next_request_id
            .checked_add(1)
            .ok_or_else(|| BridgeError("request ID space exhausted".into()))?;
        let request = json!({
            "contract_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "command": command,
            "payload": payload,
        });
        let mut encoded = serde_json::to_vec(&request)
            .map_err(|error| BridgeError(format!("cannot encode IPC request: {error}")))?;
        if encoded.len() + 1 > MAX_FRAME_BYTES {
            return Err(BridgeError("IPC request exceeds the 1 MiB frame limit".into()));
        }
        encoded.push(b'\n');

        let stdin = self.stdin.as_mut().expect("stdin presence checked");
        if let Err(error) = stdin.write_all(&encoded).and_then(|()| stdin.flush()) {
            self.fail_child();
            return Err(BridgeError(format!("cannot write to sidecar: {error}")));
        }

        let frame = match self.frames.recv_timeout(timeout) {
            Ok(Ok(frame)) => frame,
            Ok(Err(error)) => {
                self.fail_child();
                return Err(BridgeError(format!("sidecar stdout failed: {error}")));
            }
            Err(error) => {
                // A late response would desynchronize the next exchange.
                self.fail_child();
                return Err(BridgeError(format!("sidecar response timeout or exit: {error}")));
            }
        };

        let response: Value = match serde_json::from_slice(&frame) {
            Ok(value) => value,
            Err(error) => {
                self.fail_child();
                return Err(BridgeError(format!("invalid sidecar response JSON: {error}")));
            }
        };
        let valid = response.get("contract_version").and_then(Value::as_u64)
            == Some(PROTOCOL_VERSION)
            && response.get("request_id").and_then(Value::as_str) == Some(request_id.as_str())
            && response.get("ok").and_then(Value::as_bool).is_some();
        if !valid {
            self.fail_child();
            return Err(BridgeError("sidecar response envelope or request ID mismatch".into()));
        }
        Ok(response)
    }

    /// Close stdin, wait for the grace period, then force-terminate if needed.
    /// Returns true when force termination was required.
    pub fn shutdown(mut self, grace_period: Duration) -> Result<bool, BridgeError> {
        self.stdin.take();
        let deadline = Instant::now() + grace_period;
        loop {
            if self.child.try_wait()?.is_some() {
                self.broken = true;
                return Ok(false);
            }
            if Instant::now() >= deadline {
                self.child.kill()?;
                self.child.wait()?;
                self.broken = true;
                return Ok(true);
            }
            thread::sleep(Duration::from_millis(10));
        }
    }

    fn fail_child(&mut self) {
        self.broken = true;
        self.stdin.take();
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

impl Drop for SidecarClient {
    fn drop(&mut self) {
        self.stdin.take();
        if self.child.try_wait().ok().flatten().is_none() {
            let _ = self.child.kill();
            let _ = self.child.wait();
        }
    }
}

fn read_frames<R: io::Read + Send + 'static>(stdout: R, sender: SyncSender<Result<Vec<u8>, String>>) {
    let mut reader = BufReader::new(stdout);
    loop {
        match read_bounded_line(&mut reader) {
            Ok(Some(frame)) => {
                if sender.send(Ok(frame)).is_err() { return; }
            }
            Ok(None) => {
                let _ = sender.send(Err("sidecar closed stdout".into()));
                return;
            }
            Err(error) => {
                let _ = sender.send(Err(error.to_string()));
                return;
            }
        }
    }
}

/// Read one newline-terminated frame without buffering beyond the maximum.
/// Oversized frames are drained through their newline before the channel fails.
fn read_bounded_line<R: BufRead>(reader: &mut R) -> io::Result<Option<Vec<u8>>> {
    let mut frame = Vec::new();
    let mut oversized = false;
    loop {
        let available = reader.fill_buf()?;
        if available.is_empty() {
            if oversized || !frame.is_empty() {
                return Err(io::Error::new(io::ErrorKind::InvalidData, "incomplete or oversized sidecar frame"));
            }
            return Ok(None);
        }
        let newline = available.iter().position(|byte| *byte == b'\n');
        let consumed = newline.map_or(available.len(), |index| index + 1);
        if frame.len().saturating_add(consumed) > MAX_FRAME_BYTES {
            oversized = true;
        }
        if !oversized {
            frame.extend_from_slice(&available[..consumed]);
        }
        reader.consume(consumed);
        if newline.is_some() {
            if oversized {
                return Err(io::Error::new(io::ErrorKind::InvalidData, "sidecar frame exceeds 1 MiB"));
            }
            frame.pop();
            return Ok(Some(frame));
        }
    }
}
