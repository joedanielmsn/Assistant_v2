# HLNA v3 — Source Reuse and Provenance Register

**Purpose:** Record what HLNA borrows, from where, under what license, and how it is integrated. This file must be updated before code is copied, vendored, or distributed.

## 1. Rules

For every adopted component:
1. Record authoritative upstream (not merely a mirror).
2. Pin exact commit/tag and inspection date.
3. Verify license at that revision and for the exact paths.
4. Audit submodules, bundled assets, models, generated files, and transitive dependencies separately.
5. Record exact source paths and local modifications.
6. Record integration method: copy, vendor, library dependency, subprocess, API, or protocol.
7. Preserve notices and comply with redistribution obligations.
8. Record tests/validation and known limitations.
9. Record how to update or replace the component.

A repository-level license does not automatically cover every asset, model, submodule, or dependency.

## 2. Candidate register

| Project | Candidate role | Current status | Key checks |
|---|---|---|---|
| Pan-Agent | Complete desktop/backend foundation | Leading candidate; not selected | Canonical upstream, exact license/revision, API security, Wayland, packaging, maintenance |
| Goose / oi-kit | Agent runtime alternative | Serious challenger; not selected | Crate stability, embedding API, approval hooks, cancellation, storage integration, license |
| Open Interpreter Workstation | Workspace/goal execution concepts | Selective donor | Component boundaries, sandbox behavior, license, runtime duplication |
| Nod | Security and computer-use reference | Design reference | License, trust boundaries, secret handling, telemetry defaults, Wayland |
| Personal Jarvis | Specialist agents, routines, voice, knowledge | Feature donor | Exact repository identity, revision-specific license, separability, dependency coupling |
| SenClaw | Rust/local-first patterns | Watchlist | Maturity, license, platform support, maintainers |
| sherpa-onnx | Offline voice engine | Optional candidate | Engine and model licenses, language quality, footprint, packaging |
| Screenpipe | Screen capture/context | Not core; optional only | Current license, commercial redistribution, privacy, Wayland, CPU/RAM/GPU impact |
| Browser Use | Browser automation | Candidate for comparison | License, isolation, browser support, resource use, integration surface |
| Taurus AI Shell / Zanto | Experimental Rust/Tauri patterns | Reference only | Maturity, maintenance, security, exact licenses |

## 3. Initial integration policy

- Do not combine entire candidate applications.
- Select one desktop shell, one agent execution engine, one canonical memory store, one permission engine, and one primary browser engine.
- Prefer stable APIs and process boundaries where they reduce coupling.
- Keep adapters small and testable.
- Avoid copying code when a maintained library/API is sufficient.
- Avoid adding a dependency merely because it has an attractive feature list.
- Do not import a component whose license cannot be confidently understood.

## 4. Per-component record template

### [Component name]
- Upstream URL:
- Canonical source confirmed:
- Commit/tag:
- Inspection date:
- License at pinned revision:
- Additional asset/model/dependency licenses:
- Exact paths reused:
- Integration method:
- Local modifications:
- Runtime dependencies:
- Security boundary:
- Platform limitations:
- Validation performed:
- Notices required:
- Update strategy:
- Replacement strategy:
- Decision and rationale:

## 5. Known licensing cautions

- Pan-Agent: confirm canonical upstream and the exact license at the selected revision; do not rely solely on a mirror.
- Personal Jarvis: disambiguate similarly named repositories and inspect license history.
- Screenpipe: current source licensing has been reported to differ from older MIT releases. Confirm current terms and commercial redistribution rights before any use.
- Open Interpreter and Nod: inspect all selected components and dependencies; do not infer that every submodule or bundled asset shares the top-level license.
- sherpa-onnx: separately review model weights, voice assets, and language data.
- Browser automation projects: inspect browser binaries, drivers, and transitive packages.

This register is not legal advice. If a license creates material uncertainty for a distributed product, pause adoption and obtain appropriate review.
