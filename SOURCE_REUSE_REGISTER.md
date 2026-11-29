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
| Pan-Agent | Complete Tauri/React + Go desktop/backend | Whole-app finalist; not selected | Canonical GitLab source, security hardening, API boundary, Wayland, packaging, license |
| Goose / oi-kit | Embeddable Rust agent runtime | Runtime finalist; not selected | Crate stability, approval operation, cancellation, storage integration, Ollama, license |
| Interpreter Workstation | Complete Electron workstation + OIX runtime | Whole-app finalist; not selected | Wayland, resource footprint, build chain, OIX pinning, workspace/approval policy, dependency licenses |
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


## 6. Initial source evidence — 29 November 2026

### Pan-Agent
- GitHub mirror: https://github.com/Euraika-Labs/pan-agent
- Stated source of truth: https://git.euraika.net/euraika/pan-agent
- Inspected mirror revision reference: 14555a81eb1bba3b02a42173ff2a44c077b9500e (verify against canonical GitLab before adoption).
- Inspected files: README, go.mod, SECURITY.md, security model, Phase 12 design, Linux platform documentation.
- License stated by mirror: MIT; verify at canonical upstream and pinned revision.
- Risks: unauthenticated localhost API, plaintext .env credentials, limited threat model, X11/XWayland-only Linux PC control.

### Goose / oi-kit
- Upstream: https://github.com/aaif-goose/goose
- Inspected source revision reference: c546eaa1cd02696e4cd628e203df51429e158175.
- Inspected files: oi-kit agent README, operations guide, hello-world example, Ollama provider implementation.
- Project license: Apache-2.0; verify crate-specific manifests/notices at pinned revision.
- Risks: approvals are optional and must be added by host; APIs evolve; example shell is unsandboxed.

### Interpreter Workstation
- Upstream: https://github.com/openinterpreter/interpreter-workstation
- Inspected files: README, package.json, docs/goals.md, docs/overlay-architecture.md.
- Recent release inspected: v0.2.264 (26 November 2026), with Linux and Windows assets.
- Project source license: Apache-2.0; docs CC BY 4.0; pinned submodules, runtime binaries, and models retain their own terms.
- Risks: Electron host, Node/pnpm/Bun/Rust/submodule build surface, OIX runtime pinning, native Wayland capability not yet verified.
