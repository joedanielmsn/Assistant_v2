# Cross-Platform Code Sandbox Research

**Status:** Research candidate; not approved for production use  
**Updated:** 29 November 2026  
**Required platforms:** Windows first, then CachyOS Linux  
**Goal:** Run model-written scripts and specialist tools without silently granting the user's full account privileges.

## 1. Executive finding

A promising new candidate is **Arapuca**, an Apache-2.0 Rust process-sandbox library with native Linux and Windows implementations. It is designed for untrusted code and exposes a Rust API plus a C ABI for Python/Go/C consumers. If it survives an independent audit and target-machine tests, it could remove the need to rely on Docker being installed.

This matters because both leading assistant candidates currently have unsafe fallback behavior:
- LaRuche runs shell/code tools with the node's user privileges by default; Docker sandboxing is opt-in.
- Sentient's default sandbox backend uses Docker only if it is already running; otherwise it falls back to a local process. The process has environment and temp/home isolation but no OS filesystem/network/privilege boundary.

The HLNA rule remains: if the sandbox is unavailable or any required layer fails, do not execute the code on the host. Return a clear error or use a separately approved safe alternative. Never silently fall back.

## 2. Arapuca — leading cross-platform process-sandbox candidate

- Repository: https://github.com/LeGambiArt/arapuca
- License: Apache-2.0
- Inspected version: 0.2.9
- Latest inspected release: v0.2.9 (14 Oct 2026); repository updated 27 Nov 2026.
- Project created 11 Apr 2026; 21 GitHub stars at inspection. New and not yet a mature, widely proven dependency.
- Rust 1.85+, edition 2024. Cargo package currently sets publish=false; integrate by reviewed git dependency/vendor or build a shared library, not by assuming crates.io distribution.
- Rust library crate types: rlib, cdylib and staticlib. C ABI can be consumed from C/C++/Go/Python. Linux SDK release packages exist; Windows release currently provides a CLI binary, while SDK/library can be built from source.

### Linux isolation

- Landlock filesystem allowlists (read-only and read-write paths).
- Seccomp BPF syscall filters with strict and baseline profiles.
- Network namespace isolation; direct networking can be denied, with optional restricted proxy bridge for allowlisted HTTP destinations.
- PID namespace, user namespace and process lifecycle hardening.
- Cgroups v2 memory/CPU/PID limits; POSIX rlimits for file size/open files/CPU time.
- Structured audit events for applied/skipped layers, environment filtering, file/process/network events and resource usage.
- Optional KVM/libkrun micro-VM mode is experimental and Linux-only.

Linux requirements/caveats:
- Landlock requires Linux 5.13+.
- Resource limits need cgroups v2 with delegated controllers; if these are not available, a Required policy must fail closed. BestEffort is not acceptable for HLNA's hard memory/CPU limits unless the missing limit is separately enforced.
- Network namespaces depend on unprivileged user namespace support and kernel configuration. Do not assume CachyOS policy enables every required feature.
- Strict seccomp may block some build tools/runtime features; baseline is less restrictive and must be assessed per workload.
- Linux adversarial integration tests exist and CI runs them in Fedora with additional SYS_PTRACE capability. This is stronger than README-only evidence, but not proof for the user's exact CachyOS kernel/systemd/cgroup configuration.

### Windows isolation

- AppContainer deny-by-default filesystem and network isolation; explicit access is granted only to configured paths.
- Job Objects for memory/CPU/process limits and kill-on-parent-close.
- Restricted tokens and low integrity as defense in depth.
- Process mitigations: DEP, ASLR, strict handle checks, Win32k restrictions, extension point restrictions and remote-image-load blocks.
- Child-process restrictions can be applied when subprocesses are not needed.
- Explicit handle inheritance list and environment hardening.
- Original DACLs are saved and restored during cleanup.

Windows caveats:
- 64-bit Windows 10+ required; AppContainer creation is user-mode and does not require admin.
- Project documents no desktop/window-station isolation and no per-process file-size limit.
- Windows CI builds and runs unit tests, but the separate end-to-end integration job is Linux-only. The Windows AppContainer path needs real Windows 10/11 integration tests before use.
- Python/Node/npm/build toolchains need explicit executable, DLL and read-path grants. Child-process restrictions and Win32k restrictions can break some workloads. Test each supported profile.
- Cleanup of AppContainer DACL grants/profile after forced termination or parent crash needs specific review.

### Maturity and supply-chain assessment

Positive:
- CI runs formatting, clippy and tests on Linux, macOS and Windows.
- Linux integration tests exercise real filesystem restrictions, network isolation, seccomp, process lifecycle and adversarial cases.
- Weekly cargo-deny audit checks advisories, licenses, bans and sources.
- Release workflow builds Windows/Linux/macOS binaries, checksums artifacts and signs them with Sigstore cosign.
- Fail-closed is an explicit design principle: required restrictions must apply before target code runs.

Risks:
- Project is very new (0.2.x, created in 2026, small community); do not treat its security claims as independently proven.
- Windows end-to-end AppContainer coverage is not equivalent to Linux integration coverage.
- Kernel/OS sandbox code is high-stakes infrastructure; HLNA must pin an exact reviewed commit/release, keep a threat model, audit updates and run adversarial tests before upgrading.
- The project includes a large optional micro-VM feature set; HLNA should not enable or bundle that unless it proves necessary. Standard process isolation is enough for the first test.
- Do not claim "kernel-enforced isolation" makes escape impossible. It reduces blast radius; OS/kernel vulnerabilities remain possible.

## 3. Other code-execution options

### Deno permission sandbox

- Official docs: https://docs.deno.com/runtime/reference/permissions/
- JavaScript/TypeScript runtime with no arbitrary filesystem, network, environment or subprocess access by default; permissions can be scoped by path/host.
- Permission audit logs are supported.
- Critical caveat from Deno's own security docs: allowing subprocess execution (--allow-run) lets child programs run outside the parent's permission sandbox. FFI/native addons also escape the JS-level permission model.
- Best role: safe JS/TS task scripting with no subprocess/FFI, not a general native shell sandbox. Do not grant --allow-run to untrusted model code.

### Pyodide in a Web Worker

- Official docs: https://pyodide.org/en/stable/usage/webworker.html
- Runs Python compiled to WebAssembly in a separate worker, keeping long-running computation off the UI thread.
- Python compatibility is limited: threading, multiprocessing, subprocess and sockets are unavailable or nonfunctional; network calls go through browser fetch and are constrained by browser/CORS behavior.
- Best role: isolated Python data manipulation and calculations through a narrow host bridge, not general PC automation, native builds or shell execution. Measure startup/runtime cost and package compatibility.

### Docker / Podman

- Strong practical option where already installed, but HLNA must not require users to manually install and configure them.
- Bundling a full container runtime creates install/maintenance/privilege complexity and still requires platform-specific setup.
- Keep as an optional backend if present, never as the only sandbox strategy.

## 4. Recommended HLNA execution policy

Use a tiered execution model with one deterministic broker:

1. **Native typed tools** — normal HLNA functions (files, browser, OS UIA/portal actions) execute through their own adapters and permission checks. Do not send these through a generic shell.
2. **Safe script runtime** — Deno without subprocess/FFI or Pyodide for narrow JS/Python calculations and transformations. No host filesystem/network by default; only explicit structured input/output.
3. **Native process sandbox** — Arapuca candidate for model-written Python/Node/build/test processes, with workspace-only read/write, no host secrets, network denied by default, process/resource limits and an audit receipt.
4. **Privileged host actions** — not exposed to sandboxed code. They return to the HLNA broker as typed requests and require a separate user approval before the OS adapter acts.

Policy details:
- Sandbox profile is derived from a trusted HLNA policy template, not arbitrary model arguments.
- Model code cannot change its own read/write paths, network allowlist, resource limits, environment or sandbox mode.
- Only a dedicated workspace is writable; source project paths can be mounted read-only or with narrow write access.
- Provider keys, cookies, tokens, browser profiles and user home directories are never mounted into the sandbox.
- Network is denied by default. Any proxy/allowlist is host-controlled and action-specific.
- Resource limits (memory, CPU, PIDs, file size, runtime, output size) are mandatory.
- No sandbox downgrade. If the platform cannot enforce required controls, execution is refused or routed to a safe script runtime.
- All launches, applied layers, policy, output hashes and exit status are recorded in the activity journal without logging secrets.

## 5. Foundation impact

- **LaRuche:** Arapuca could replace its optional Docker-only shell/code isolation with a native Rust library, but the agent permission core, MCP/automation approval paths and browser control still require hardening. Rust-to-Rust integration is attractive.
- **Sentient:** Arapuca could be called through its C ABI or a narrow Rust helper service. Python-to-C FFI is possible but introduces wrapper/lifecycle work. Disable code execution until the native sandbox is fully integrated. Also fix swarm approval bypass and add OS desktop control.
- **Pan-Agent/JARVIS:** C ABI may be usable from Go/Python, but the authorization gaps remain separate from sandboxing.
- **Conduit:** already has Windows workflow confinement, but Arapuca may offer a more general reusable process boundary if compatible; do not add a second sandbox without a concrete need.

## 6. Next validation gates

Before adopting Arapuca:
1. Pin a reviewed release/commit and inspect Windows AppContainer DACL cleanup, handle inheritance, child process rules, and failure paths.
2. Build and run the Windows sandbox against Python, Node, git, a small test runner, and a deliberately hostile test suite; verify denied filesystem/network/secret/desktop access.
3. On CachyOS, verify kernel Landlock ABI, seccomp, unprivileged user namespaces, network namespaces, cgroups v2 delegation and systemd user-slice resource controllers.
4. Run the same adversarial suite on CachyOS and confirm every requested layer is applied; no best-effort downgrade for mandatory restrictions.
5. Measure process launch overhead, idle overhead (should be none when no sandboxed child runs), CPU/memory caps and throughput. A process sandbox should not add background cost to normal chat.
6. If any platform cannot meet the policy, keep native process execution disabled there until an equally strong alternative exists.

## 7. Current conclusion

Arapuca is the most promising newly discovered cross-platform native process-sandbox candidate. It could make both Rust-based and Python/Go-based assistant foundations viable without Docker prerequisites. It is still a new 0.2.x project with uneven platform integration-test coverage, so it is a candidate to validate, not a security guarantee or approved dependency.

The architecture should isolate only the code/process execution path. Normal HLNA chat, inference, UIA/Wayland actions and voice should not run inside the sandbox. Therefore, sandboxing should have near-zero idle overhead and should not slow ordinary assistant use.


## 8. Arapuca profile defaults and exact revision

Inspected current source revision: f1f95746f10ba4eb09f5a2a515f57c6fec78662f (24 Nov 2026). Published release v0.2.9 is dated 14 Oct 2026, so pinning the release tag and pinning current main are not the same choice; use the release unless a reviewed later fix is required.

Important configuration details from Profile:
- Process isolation is the default isolation type.
- Strict seccomp is the default profile.
- CgroupPolicy defaults to Required, but max_memory_mb, max_cpu_pct and max_pids are zero by default (no resource cap). HLNA must explicitly set all mandatory limits; do not mistake Required for limits that were never requested.
- allow_exec defaults false. This is good for short scripts; toolchains that need child processes require an explicit profile with allow_exec true while retaining filesystem/network/CPU/memory restrictions.
- use_netns defaults false; strict seccomp blocks Internet socket creation. A host-controlled allowlist proxy requires an explicit network-namespace configuration.
- lpac defaults false. Standard AppContainer still denies filesystem access by default; LPAC tightens access further but can break non-Microsoft binaries, so test before enabling.
- Audit events are disabled when no sink is configured, giving zero audit overhead when unused. HLNA should enable a low-volume sink for actual sandboxed launches and record applied/skipped layers.

The Windows implementation explicitly says AppContainer is always engaged, including the zero-explicit-path case; this avoids a previous restricted-token-only fallback that lacked filesystem read confinement. It also saves/restores DACLs during normal cleanup and uses a Job Object with kill-on-close. Review abnormal parent-crash cleanup and ensure orphaned DACL grants cannot become reusable or persist in a harmful way.

The Linux implementation validates workspace paths, rejects cgroup paths, uses a minimal environment and explicit inherited-FD list, and can fail before launching if mandatory controls cannot be established. Resource limits and cgroup delegation must be verified on the actual CachyOS user session.


## Windows AppContainer source audit — 29 November 2026

Inspected Arapuca revision `f1f95746f10ba4eb09f5a2a515f57c6fec78662f`, principally `src/platform/windows.rs` and `src/process.rs`.

Positive findings:
- The Windows path always creates an AppContainer; it does not silently fall back to a restricted token when no paths are granted.
- AppContainer is created with a deny-by-default filesystem posture, then explicitly granted read/write access to configured paths and the sandbox temp directory.
- Child creation uses `CreateProcessW` with `PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES`, an explicit inherited-handle list, atomic Job Object assignment, and process mitigation policies.
- Job Objects enforce kill-on-close, with optional memory/process/CPU caps and UI restrictions.
- The environment replaces the caller's profile, temp, PATH and related home variables with sandbox values.
- Child-process creation can be restricted when `allow_exec=false`; HLNA still needs to set this and all resource caps explicitly.

Important lifecycle caveat:
- The Job Object handle is retained by the parent and configured with kill-on-close, so a parent crash should cause Windows to terminate the job's child processes.
- However, AppContainer DACL grants and profile cleanup are performed by the parent-side `Process::wait`/cleanup or `Drop` path. A hard parent crash cannot run Rust `Drop`; the child is killed by the Job Object, but the granted DACL entries and AppContainer profile may remain.
- The profile name is derived from task ID plus parent PID. On a later name collision, `create_app_container` deletes the stale profile and retries. The inspected code does not demonstrate a durable crash-recovery journal that restores every DACL before reusing a profile name. This is a cleanup/recovery risk to test, not a demonstrated privilege-escalation exploit.
- `restore_dacl` restores the previously saved security descriptor to the path. This needs concurrency testing: if another process legitimately changes that path's ACL while the sandbox is running, restoration could overwrite that intervening change. A safer design would remove only the ACE added for the sandbox SID or serialize ACL changes.

Test-coverage limitation:
- The Windows-specific test module contains argument quoting, working-directory conversion and environment-construction unit tests. The inspected revision does not show an end-to-end Windows test that launches a child, proves denied-by-default file access, proves only explicitly granted paths work, verifies network denial, tests child-process containment, kills the parent abruptly, and checks DACL/AppContainer cleanup.
- The repository CI's Windows coverage therefore should not be treated as proof of the full AppContainer security boundary. HLNA must run a focused Windows integration suite on real Windows before relying on it.

Current decision:
Arapuca remains the most promising Docker-free cross-platform sandbox candidate in this research set, but it is not yet approved as HLNA's mandatory code-execution boundary. Require fail-closed behavior, explicit CPU/memory/process limits, no network by default, parent-crash cleanup validation, and Windows end-to-end isolation tests. The broker must independently authorize the operation before constructing the sandbox profile.
