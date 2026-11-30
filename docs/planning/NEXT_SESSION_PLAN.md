# Next work session — HLNA

**Working branch:** `integration/row-bot-v5.4.0`  
**Environment:** Windows only. The previous CachyOS machine is unavailable.  
**Current foundation direction:** Row-Bot v5.4.0, pinned for audit only; no upstream application source has been imported.

## Verified repository state — 30 November 2026 (continued)

- `main` and `integration/row-bot-v5.4.0` were both checked through GitHub and point to `b4915a5dccd3a530c0ce23b1697f0b003b7863c1`.
- The repository tree is organized and contains the planning, research, architecture, governance, scripts, packaging, integration, tests, artifacts and source placeholders.
- `upstream/row-bot` is an audit-only gitlink pinned at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- No Row-Bot application source has been imported.
- The exact upstream Windows installer builder, Inno Setup script, payload manifest, payload trimming rules, root dependency groups, lockfiles and asset manifests have been inspected statically.
- No Windows build, installed-app launch, runtime benchmark or licence scanner execution has been performed in this session. The scanner and preflight have since received static code updates; neither has been executed on the user's Windows machine.

## Session objective

Close the remaining Row-Bot proof-of-fit and compliance gaps without importing a broad all-extras runtime or weakening HLNA's privacy/security requirements. Use the smallest useful Windows baseline first.

## Ordered work

1. **Finish the exact payload inventory**
   - Reconcile `installer/row_bot_setup.iss`, `installer/build_installer.ps1`, `scripts/app_payload_manifest.py` and `payload_trim.json`.
   - A recursive pinned Git-tree inventory is now recorded: static/ is 33.0 MB (20 buddy packs account for 25.8 MB; 86 WOFF2 files across 25 font families account for 3.06 MB); sounds, bundled skills, tool guides and docs-site docs are separately counted. This is source-tree evidence, not a final installer manifest.
   - Next generate a recursive path/size/SHA-256 manifest from the actual staged Windows payload and map every font, icon, sound, image, bundled skill, guide and model asset to its provenance/licence.
   - Separate files bundled in the installer from assets fetched after install, separately deployed services, and user-installed tools.
   - Confirm WebView2 detection/bootstrap requirements and clean-install/offline behavior.

2. **Complete dependency licensing**
   - Create a clean Windows environment matching the exact lock and intended feature profile.
   - Use the updated `scripts/audit_dependency_licenses.py` with `--python-site-packages` and the matching `--python-scope` from a clean, target-matched environment; only that scope is reconciled against the selected interpreter. Its scope labels separate desktop frontend, learning engine, collector, relay, WhatsApp bridge and upstream runtime; review inferred labels.
   - Reconcile all 306 Python lock entries to pinned PyPI metadata and actual wheel/sdist licence texts.
   - Inventory native DLL/PYD dependencies, frontend packages, optional npm projects, model/voice assets and font/media/skill provenance.
   - Keep GPL/LGPL/MPL/custom/model terms in explicit human review; do not mark the audit clear from lockfile declarations alone.

3. **Lock the HLNA default payload profile**
   - Keep core chat, local provider support, memory, agent orchestration and safe read-only tools.
   - Keep browser, voice, embeddings, messaging, developer/designer and media capabilities modular and lazily activated.
   - Exclude install-count reporting/collector and the CUA Driver/telemetry path.
   - Exclude WhatsApp bridge from the default distribution pending separate GPL/LGPL review.
   - No surprise model/runtime downloads; show size, licence and explicit install action.

4. **Prepare and execute privacy/security replacement patches in a proof branch**
   - Remove install-count reporting end-to-end (scheduler, API, contracts, UI, tests, service and deployment).
   - Replace CUA Driver with HLNA-owned Windows adapters behind the common default-deny permission broker.
   - Preserve computer-use capability; do not remove the feature concept.
   - Audit remaining outbound requests and ensure ordinary shell/MCP/plugin processes cannot bypass the broker or be misrepresented as sandboxed.

5. **Establish the minimal Windows proof**
   - Run the updated `scripts/windows-preflight.ps1` and record its results. It now checks WebView2 in per-user/per-machine registry locations and validates the `python` PATH command; installer mode also checks Tcl/Tk.
   - Prefer the smallest locked dependency profile that still exercises core chat and one read-only tool.
   - Build frontend and launch from source before attempting the full installer.
   - Connect an existing local Ollama instance; do not download a model automatically.
   - Complete one chat, persistence/reopen, one harmless read-only tool, approval/denial/cancellation, and outbound-network observation.
   - Capture startup, idle CPU/RAM/process count and active behavior. Do not claim resource fit without measurements.

6. **Controlled source adoption**
   - Use `ROW_BOT_SOURCE_ADOPTION_RUNBOOK.md` only after all mandatory gates pass.
   - Import as a Git subtree under one canonical path, preserve upstream history where practical, retain LICENSE/NOTICE, create provenance/SBOM and record local patches.
   - Do not import yet.

7. **Update roadmap and source reuse register**
   - Record exact commands, commit IDs, generated manifests, licence evidence and executed checks.
   - Keep `main` updated only with reviewed, verified milestones.

## Tooling changes in this work session

- `scripts/audit_dependency_licenses.py` now labels lockfiles by distribution scope, distinguishes lock-only inventory from selected installed Python metadata, supports repeated `--python-site-packages`, an explicit `--python-scope`, lockfile `--scope` filters, and version-mismatch reporting. It does not verify licence texts or bundled files.
- `scripts/windows-preflight.ps1` now checks WebView2 Evergreen Runtime, the `python` command expected by the installer, and Tcl/Tk in installer mode; development mode accepts Python 3.12 or 3.13. This was a static script edit only; execution on Windows remains pending.
- Static tree inventory at the pinned upstream commit quantified bundled assets; fonts and vendor scripts still need exact licence-file mapping. No installer payload hashes or native binary inspection have been produced.

## Decisions already settled

- HLNA project licence: Apache-2.0; third-party licences remain independent.
- Row-Bot v5.4.0 is the approved foundation direction subject to proof-of-fit; LaRuche v1.7.0 remains fallback.
- Windows is the only currently available development/test platform. CachyOS/Linux remains a required future target.
- Runtime efficiency and responsiveness matter more than minimizing installer size.
- Local-first, no telemetry, explicit permissions, and Low Power mode are non-negotiable.
- No user decision is currently required.

## Important status labels

- **Static audit:** source/configuration reviewed; not executed.
- **Executed check:** command ran and its result is recorded.
- **Build:** successful artifact generation, not proof of runtime correctness.
- **Runtime test:** app launched and behavior observed on the stated OS.
- **Performance measurement:** actual process/resource metrics captured on stated hardware.

Do not collapse these into a generic “tested” status.


## Follow-up findings — vendor assets and payload evidence (30 November 2026)

- Exact pinned-tree inspection found one obvious adjacent static-asset licence file: `static/pages/chart.js-LICENSE.md` (Chart.js MIT).
- Readable bundle headers identify `vis-network.min.js` as vis-network 9.1.9 (Apache-2.0 OR MIT) and reveal.js as 5.1.0 (MIT); vis-network's bundle also embeds core-js 3.33.0 provenance/license metadata. Preserve all applicable notices and reconcile against exact upstream releases.
- Mermaid is a 2,963,890-byte bundled minified file. The source fetch endpoint could not return its content, so its exact bundled version/license is still unresolved. Do not assume a version or license from its filename.
- Font manifest maps 86 WOFF2 files to 25 families/weights but contains no upstream version, source URL, copyright or licence. The buddy README documents image-model generation for 14 packs added in v5.3.4, but does not establish rights/provenance for all 20 packs. Two WAV files and remaining visual assets also need per-file records.
- New requirement: generate a SHA-256 payload manifest from the actual staged Windows payload, including source category, exact upstream version/commit, licence/notice, modification state and distribution disposition. Git-tree byte totals are not installed/installer measurements.
- Do not ask the user to run the Windows preflight yet; first prepare a concise command batch that both checks prerequisites and captures exact machine versions. User has offered to execute Windows-only commands when that batch is ready.


## First Windows command batch — when ready to run (30 November 2026)

The next useful user-side action is a read-only prerequisite snapshot, not an application build. Run this from the repository root in PowerShell while on `integration/row-bot-v5.4.0`:

```powershell
git status --short --branch
git branch --show-current
git rev-parse HEAD
powershell -ExecutionPolicy Bypass -File .\scripts\windows-preflight.ps1 2>&1 |
  Tee-Object -FilePath .\artifacts\windows-preflight.txt
git status --short
```

The preflight initializes/updates only the pinned audit submodule and checks Git, Node/npm, Python, uv and WebView2. It does not install packages, change system settings or build the app. Send back the terminal output (or the generated `artifacts/windows-preflight.txt`) and the final `git status` output. Do not run `-ForInstaller` yet; MSVC/Inno Setup are not needed for this first environment snapshot.

If the repository is not currently cloned on the Windows machine, or the branch/commit differs, stop before running the script and report that rather than creating another clone or changing branches blindly.
