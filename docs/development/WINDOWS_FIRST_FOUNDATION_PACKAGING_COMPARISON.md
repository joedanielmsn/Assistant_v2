# Windows-First Foundation Packaging Comparison

Research update: 2026-11-29

This comparison evaluates actual release workflows and operator-facing readiness evidence for three Rust/Tauri-oriented candidates. It does not select a foundation.

## Summary

| Candidate | Windows build evidence | Installer / first-run evidence | Important caveat |
|---|---|---|---|
| Plumbq | GitHub Actions Windows MSVC matrix | MSI + NSIS; Rust MCP and CLI sidecars bundled | API-testing product, not a personal assistant |
| LaRuche | Separate Windows Rust build and desktop bundle jobs | NSIS + MSI; full node embedded in standalone installer | Release workflow has documented asset-staging failures and complex dual complete/client bundles |
| Pan-Agent | Windows release matrix; Go sidecar + Tauri shell | NSIS + MSI; updater metadata and CLI artifact | Unsigned Go binaries can trigger Defender; Wayland PC control unsupported; manual packaged-app smoke test still required |

## 1. Plumbq

Inspected:
- `.github/workflows/release.yml`
- `scripts/build-sidecars.mjs`
- `docs/RELEASING.md`
- `apps/desktop/src-tauri/tauri.conf.json`

The release workflow builds on `windows-latest` for `x86_64-pc-windows-msvc`. It explicitly compiles the MCP server and CLI as Rust sidecars, then invokes Tauri packaging. Release documentation identifies Windows MSI and NSIS setup installers. Signing is optional; unsigned builds are still produced. Draft releases are used so artifacts can be inspected before publishing.

**Assessment:** strong reusable pattern for a self-contained Tauri app with bundled Rust services. Windows installer generation is demonstrably automated. It does not demonstrate HLNA's more complex runtime bundle (local model backend, sandbox worker, browser and desktop automation).

## 2. LaRuche

Inspected:
- `.github/workflows/release.yml` at revision `0bbf06ca800b4375ec58aeb2bfb4c033d5b91229`

LaRuche has a Rust build matrix for Windows, Linux and macOS. Its desktop release job builds the node executable, stages it into the Tauri resource bundle, and creates separate "complete" and "client" desktop variants. The Windows job stages NSIS and MSI installers for both variants.

The workflow comments document real packaging mistakes that had previously caused missing artifacts despite apparently successful jobs: AppImage cleanup between bundle runs, path flattening during artifact upload, naming normalization, and a strict expected-installer count. This shows active operational learning, but it also signals a more complicated release pipeline than a single app + sidecars.

**Assessment:** useful proof that the full Rust node can be embedded into a Windows Tauri installer, matching a no-prerequisite first-run objective. However, the separate client/complete modes add complexity HLNA may not need. Its release workflow should be treated as promising but inspected for current release status and artifact consistency before adopting.

## 3. Pan-Agent

Inspected:
- `.github/workflows/release.yml`
- `docs/manual/Part III - Operations/06 - Release Readiness Checklist.md`
- `CHANGELOG.md`
- `docs/manual/Part III - Operations/02 - Build and Release Pipeline.md`

Pan-Agent's Windows release job builds a Go backend sidecar and a Tauri desktop app, produces NSIS/MSI installers and updater metadata, and separately uploads a CLI. It also generates SBOM artifacts and has a copyleft scan in the release workflow.

Its release checklist is unusually explicit about confidence boundaries:
- automated Go tests, API checks, frontend typecheck/lint/build and native Tauri preflight;
- CI release matrix completion;
- a manual packaged-app smoke test covering first-run setup, backend health, chat streaming, tool invocation and an approval-required action;
- an explicit warning that CI does not fully exercise the packaged WebView2 application.
The docs state that Windows installers are unsigned and that Linux PC-control needs X11/XWayland, not pure Wayland.

The release workflow also explicitly discusses Defender ML false positives for Go binaries and includes hash publication / submission guidance. This is a real distribution friction for users installing on Windows, not just a theoretical concern.

**Assessment:** Pan-Agent has the most mature written release-readiness discipline of these three in the inspected material, but that discipline also reveals unresolved shipping caveats. Its Go + Rust/Tauri stack is a plausible runtime candidate, but its security bypasses identified in the earlier audit remain a blocker to adopting it unchanged. Its Windows unsigned status and Defender false-positive reports are also relevant to HLNA's first-run experience.

## 4. Implications for HLNA

1. **Windows-first is technically practical** with Tauri and bundled sidecars. We do not need to force users to install Rust, Go, Python or Node at runtime if the release bundle contains all required binaries.
2. **Build success is not app success.** The Pan-Agent release checklist correctly separates CI compilation from launching the installed application and checking its backend/approval flow. HLNA should keep one compact packaged-app acceptance pass for each major release, even while avoiding excessive iterative testing.
3. **Unsigned installers are a usability issue.** Windows SmartScreen/Defender warnings can make a correct build look suspicious. Code signing is optional in many open-source workflows but should be budgeted for later if feasible. At minimum, publish hashes and explain verification.
4. **Sidecar orchestration is a reusable pattern.** Rust/Go services can be bundled beside a Tauri shell, with target-triple-aware names and release automation.
5. **Keep runtime complexity measured.** A Go sidecar or Rust sidecar is not automatically faster/slower; compare idle memory, startup latency and representative workloads on the user's actual hardware before finalizing.

## 5. Current ranking by question (not overall product ranking)

- **Best broker/reference architecture:** Plumbq.
- **Best evidence of a self-contained Rust node inside a Windows desktop installer:** LaRuche.
- **Best written release acceptance / operational checklist:** Pan-Agent.
- **Best overall HLNA foundation:** still undecided. These are different strengths, and no candidate has yet demonstrated the complete feature set plus safe unified execution path HLNA requires.

No code has been copied and no foundation has been selected.
