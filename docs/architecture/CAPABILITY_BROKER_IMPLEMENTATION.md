# HLNA capability broker — first implementation slice

**Status:** Initial HLNA-owned implementation; not yet integrated into Row-Bot or exposed through a desktop UI.

## What exists

The first implementation slice under `src/hlna/security/` provides:

- Typed action requests with stable JSON-only argument validation.
- Deterministic SHA-256 fingerprints binding an approval to the exact tool, operation, arguments, target, workspace, agent, mission and request.
- Exact-match policy rules with no wildcard support.
- Default-deny behavior for unknown tools and operations.
- Risk ceilings that prevent a rule from authorizing an action above its declared risk.
- Fail-closed handling when an action requiring approval is requested by an unattended context.
- Short-lived, one-time approval tokens intended for the trusted approval UI.
- A SQLite audit sink that records decisions without storing raw arguments or filesystem targets.
- Unit tests for default deny, risk ceilings, approval binding, one-time use, unattended denial and audit persistence.

## Deliberate limitations

This is an authorization library, not a complete assistant runtime. It does not yet provide a model loop, provider transport, tool registry, UI, IPC server, migration system or OS sandbox.

The broker must become the only route to capability handlers. Do not expose `approve()` to model tools, skills, MCP servers, plugins or background agents; only a trusted UI/host approval path may call it.

The Python broker is a trusted-host policy component, **not an isolation boundary against malicious code running in the same process or under the same OS identity**. Arbitrary shell/code execution, untrusted plugin execution and untrusted MCP processes must remain disabled until a separately validated OS sandbox is integrated. A timeout or working-directory restriction is not a sandbox.

Approval tokens are in-memory and one-time; they do not survive restarts. Persistent user policy and audit history are separate concerns. Audit sink failure propagates and prevents authorization from being returned, which is fail-closed but may make the application unavailable until storage is healthy.

No upstream Row-Bot source has been copied into this implementation slice. It is original HLNA-owned code intended to integrate at the existing Row-Bot tool-dispatch boundary after the source-adoption and proof-of-fit gates pass.

## Validation

Run from the repository root with Python 3.13:

```powershell
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
```

The first integration review must verify that every tool invocation surface routes through the broker, including chat, MCP, channels, scheduled jobs, helpers and local APIs. A UI approval dialog alone is not sufficient.
