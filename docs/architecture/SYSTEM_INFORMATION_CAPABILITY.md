# System-information capability

**Status:** implemented (4 December 2026). Local Windows evidence: 155 Python unit
tests, Rust host-policy suite and Vite UI build. Not GitHub Actions evidence.

## Purpose

The assistant should be able to answer "what am I running on?" truthfully instead
of guessing, without learning anything about the person using the computer.
This is the first capability added after the tool registry, and it exercises the
intended shape: one declaration, one exact policy rule, one brokered handler, no
new IPC command and no UI change.

## Contract

Tool ID `system_information`, operation `read`, function name
`system_information_read`, risk `Risk.READ`, effect `ALLOW`.

No arguments. The schema is an empty object with `additionalProperties: false`,
and the registry refuses any call carrying an argument before authorization, so a
compromised or confused model cannot use extra fields to widen the request.

## Allowlisted output

| Field | Source | Example |
|---|---|---|
| `os_family` | `platform.system()` | `Windows` |
| `os_release` | `platform.release()` | `11` |
| `os_version` | `platform.version()` | `10.0.26100` |
| `architecture` | `platform.machine()` | `AMD64` |
| `python_version` | `platform.python_version()` | `3.14.10` |
| `implementation` | `platform.python_implementation()` | `CPython` |
| `logical_cpus` | `os.cpu_count()` | `16` |

Each string is stripped of non-printable characters and truncated to 64
characters. Fields that are absent or empty are omitted rather than filled with a
placeholder, so the model cannot over-read a value that was never observed.
`logical_cpus` is omitted when the platform does not report one.

## Explicitly excluded

Usernames, hostnames, machine/BIOS/serial identifiers, network addresses and
adapters, environment variable names or values, process inventories, installed
software, window titles, filesystem paths, disk contents and hardware serials.
Collection imports only `os` and `platform`; there is no shell, PowerShell,
`subprocess`, file read or network call, and a test parses the module AST and
asserts its only code references are those two modules.

## Policy and audit

The host default policy contains one exact rule for
`system_information.read`, derived from the same `ToolSpec` that defines the
schema. Removing the rule blocks the tool: the broker returns "No exact policy
rule exists; default deny applies" and records a `block` event. Every attempt is
appended to the immutable capability audit, including denied ones.

## Why no UI or skill

The roadmap gate for this slice was schema and policy soundness, not surface
area. The tool is offered to the model exactly like the calculator, so it needs
no opt-in skill; nothing user-facing changes, and the overlay is unaffected.

## Tests

`tests/unit/test_system_info.py` covers the allowlisted field set, value types
and bounds, the absence of username/hostname/working-directory data, truncation
and control-character stripping, the source-level "no shell / no environment"
guarantee, brokered invocation with audit evidence, rejection of unexpected
arguments before authorization, and default-deny behaviour when the exact rule
is removed. `tests/unit/test_host_runtime.py` verifies the tool is offered
alongside the calculator and that a real tool-call round trip reports platform
facts and records one allowed audit event.

## Follow-ups (not in this slice)

Time/timezone, memory totals and GPU/VRAM reporting would each need a new
decision: system memory needs a dependency or a platform-specific call, and VRAM
would have to come from the Ollama `/api/ps` surface rather than the OS. None of
them are needed for the assistant to answer the question it currently asks.
