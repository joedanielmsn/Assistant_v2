# Next work session — HLNA

**Working branch:** `integration/row-bot-v5.4.0`  
**Environment:** Windows only. The previous CachyOS machine is unavailable.  
**Current foundation direction:** Row-Bot v5.4.0, pinned for audit only; no upstream application source has been imported.

## Verified repository state — 30 November 2026 (continued)

- `main` and `integration/row-bot-v5.4.0` were both checked through GitHub and point to `b282914daa7ef10fc9c1d4b17d62a23627bdaeeb` before the Windows preflight update in this session.
- The repository tree is organized and contains the planning, research, architecture, governance, scripts, packaging, integration, tests, artifacts and source placeholders.
- `upstream/row-bot` is an audit-only gitlink pinned at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
- No Row-Bot application source has been imported.
- The exact upstream Windows installer builder, Inno Setup script, payload manifest, payload trimming rules, root dependency groups, lockfiles and asset manifests have been inspected statically.
- No Windows application build, installed-app launch or runtime benchmark has been performed. The Windows development prerequisite preflight has passed, and the lockfile-only licence inventory has now executed successfully (see the 30 November verification addenda below).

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
   - A first lockfile-only inventory has been generated successfully on Windows: 2,596 records across seven scopes (desktop frontend 414, documentation site 1,289, optional learning engine 152, optional WhatsApp bridge 117, install-count service 159, Railway relay 159, upstream desktop runtime 306). Statuses: 2,062 declared licences needing verification, 73 human-review-required, 458 locked packages not reconciled to an installed environment, and 3 unknown licences.
   - This run did not inspect an installed environment; the 458 records are expected lock-only status, not proof that packages are missing. It is also not a licence compatibility verdict. Scope classification is path-based and must be reviewed.
   - Next create a clean Windows environment matching the intended minimal feature profile, then run the scanner with `--python-site-packages` and the matching `--python-scope`. Reconcile exact package versions and inspect actual wheel/sdist licence texts.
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

- `scripts/audit_dependency_licenses.py` now labels lockfiles by distribution scope, distinguishes lock-only inventory from selected installed Python metadata, supports repeated `--python-site-packages`, an explicit `--python-scope`, lockfile `--scope` filters, and version-mismatch reporting. Its first Windows lockfile-only run produced 2,596 records with 2,062 declared-license-needs-verification, 73 human-review-required, 458 locked-not-reconciled-to-environment, and 3 unknown-license statuses. It does not verify licence texts or bundled files.
- `scripts/windows-preflight.ps1` checks WebView2 Evergreen Runtime, the `python` command expected by the installer, and Tcl/Tk in installer mode; development mode accepts Python 3.12 or 3.13. It has now passed on the user's Windows machine in development mode.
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
- Windows prerequisite verification is complete for development mode. Do not repeat it unless toolchain versions or the machine environment change. Installer-mode checks (MSVC, Inno Setup and Tcl/Tk) remain separate and are not yet required.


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


## Windows prerequisite verification — executed 30 November 2026

The user cloned the repository to `C:\Users\Daniel\Projects\Assistant_v2` and verified:
- Branch: `integration/row-bot-v5.4.0`
- Starting commit: `b282914daa7ef10fc9c1d4b17d62a23627bdaeeb`
- Working tree was clean immediately after clone.
- Pinned audit submodule: `upstream/row-bot` at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

Executed Windows development preflight passed:
- Git 2.56.1.windows.1
- Node.js v24.15.0
- npm 11.12.1 (PowerShell's `npm.ps1` wrapper is blocked by the machine execution policy; `npm.cmd` is the appropriate invocation and the preflight successfully detected npm 11.12.1. Do not weaken the execution policy merely to run npm.)
- Python 3.13.2
- uv 0.13.8
- WebView2 Evergreen Runtime 157.0.4341.60
- Row-Bot pinned commit verified.

Python note: the Python launcher also has Python 3.15.2 installed and selected as its default. Python 3.13.2 is installed at `%LOCALAPPDATA%\Programs\Python\Python313`. The user prepended that directory and its Scripts directory to the current PowerShell process PATH; this temporary session-only adjustment made `python --version` resolve to 3.13.2 and the preflight pass. No permanent PATH change or uninstall was made.

**Verification boundary:** this was a prerequisite check only. It did not install project dependencies, run the licence scanner, build the frontend/application/installer, launch HLNA, verify runtime behavior, or measure resources. The temporary PATH adjustment must be repeated in a new PowerShell session if a command requires `python` to resolve to 3.13.2.


## Licence inventory execution — 30 November 2026

The user pulled commit `d65509c9136b587c1f3a9946e1d5aec3fa6b6e26` successfully and ran:

```powershell
py -3.13 .\scripts\audit_dependency_licenses.py --root . --out .\artifacts\licence-audit
```

The command completed and wrote `artifacts/licence-audit/dependency-licenses.json` and `dependency-licenses.md`. The Markdown report recorded 2,596 package records across seven scopes: desktop frontend 414; documentation site 1,289; optional learning engine 152; optional WhatsApp bridge 117; separate install-count service 159; separate Railway relay service 159; upstream desktop runtime 306. Status counts: 2,062 `declared-license-needs-verification`; 73 `human-review-required`; 458 `locked-not-reconciled-to-environment`; 3 `unknown-license`.

This was a lockfile-only inventory: no `--python-site-packages` or `--python-scope` was supplied. Therefore 458 means “not reconciled against an explicitly selected installed Python environment,” not missing packages. The scanner classifies npm package-lock metadata only and does not inspect package licence files. All results remain preliminary evidence, not a legal compatibility determination. The generated report is machine-local output; it has not been committed.


## Follow-up audit findings — 30 November 2026 (continued)

Latest audit commit: `2def719ab53ac20533afc842d2633b895562821b`. Both `main` and `integration/row-bot-v5.4.0` point to this commit and compare identical.

- **Installer profile:** the upstream Windows requirements exporter uses `uv export --locked --all-extras --no-dev`; the standard installer verifies the `all` runtime profile. This installs optional voice, embedding, browser, designer/media, channels and developer families. Reuse embedded-Python/staging/verification/installer mechanics, not this all-extras default.
- **Startup coupling:** `row_bot.app` wires a broad integrated runtime; `startup_imports.warm()` loads the knowledge graph, MCP runtime and tools; the tool package registers 38 core modules and then attempts optional modules. Startup and shutdown directly invoke install-count. The agent module is about 480 KB and directly couples LangChain/LangGraph, provider routing, persistence and tool registration. A minimal HLNA core therefore needs a deliberately narrowed import/registration graph, not only a smaller requirements export.
- **Static assets:** `scripts/app_payload_manifest.py` copies the complete `static/` tree (except bytecode) into the app payload. That includes 20 buddy packs, 86 WOFF2 files across 25 families, and vendor scripts. The Chart.js MIT notice is present; reveal.js and vis-network have identifiable bundle headers/notices to preserve. Mermaid's exact version/licence remains unresolved. Font provenance/notice mapping and Buddy pack provenance/redistribution evidence are incomplete.
- **Recommended approach:** a thin HLNA-owned host and provider contract; first prove Ollama chat, persistence, cancellation and a read-only tool. Selectively reuse mature upstream subsystems behind the HLNA permission broker. Use an explicit static asset allowlist with per-file SHA-256 and provenance rather than wholesale static-directory copying.
- **Do not import upstream app source yet.** The remaining gates include the exact asset register, font/Buddy/Mermaid rights evidence or replacement, core dependency lock and import graph, telemetry removal, CUA replacement and permission enforcement.

### Immediate next work (assistant-led)

1. Finish the remaining static asset source/notice mapping and decide which assets are worth retaining at all.
2. Build a capability-to-module-to-dependency map for the first HLNA slice; trace import-time requirements instead of trusting upstream extra labels.
3. Draft the smallest actual locked core profile and identify the minimum source changes needed to keep optional tools from loading at startup.
4. Update the adoption recommendation only after the proof-of-fit boundary is clear. No user-side commands are needed yet.


## Further dependency-boundary findings — 30 November 2026

Latest detailed audit commit: `a502e1f4815a1b84bb45d192778d4802cc612aca`.

The startup graph has now been refined at the import-site level:

- `row_bot.app` imports models/Ollama, memory extraction, dream cycle, APScheduler tasks and channel configuration during module load; channel adapters are dynamically loaded.
- The startup warm-up imports NetworkX/NumPy knowledge graph, the MCP runtime wrapper and the tool registry. The MCP SDK itself is lazy, but the wrapper needs LangChain Core/Pydantic.
- Voice coordinator is standard-library-only; the large voice model/audio packages are in the voice extra.
- The upstream 38-module tool "core" list is not a suitable HLNA minimal default. It includes shell, mail/calendar, X, media generation/editing, custom tool building, agent/goal orchestration and updater. Many third-party imports are lazy, but module import still brings shared product coupling.
- Base dependencies and the upstream verifier's core group are broad, including hosted provider SDKs and search integrations despite a local Ollama default. NetworkX/NumPy are imported by the graph; FAISS is deferred until vector operations.

**Current architecture recommendation:** validate a thin HLNA-owned core first (desktop lifecycle/IPC, Ollama-compatible streaming chat, cancellation, SQLite conversation history, default-deny permission broker and a tiny brokered read-only tool set). Selectively reuse Row-Bot modules with clean import and licence boundaries. Keep the full LangGraph/agent runtime as a possible optional advanced capability rather than assuming it belongs in the default installation.

This remains a static assessment. Next, build an exact capability-to-module dependency map and a clean minimal import probe; do not manually prune the upstream lockfile or claim a working minimal profile before resolution and runtime checks.


## Capability map and asset provenance follow-up — 30 November 2026

Further work mapped the 38 upstream "core" tools to HLNA capabilities and first-slice decisions in audit section 15. Early candidates are calculator and bounded system information after broker adaptation. Filesystem access remains separately scoped; shell/process execution, channels, browser/computer use, MCP, voice runtimes, media/design, agents/delegation, tasks and long-term graph memory are deferred from the default profile. The upstream Ollama adapter is not a standalone drop-in because it relies on provider catalog/model types and later imports the broad models module. The upstream thread/checkpoint module similarly depends on LangGraph and other application systems.

Asset provenance was refined:
- Font download script pulls Google Fonts CSS2 responses dynamically, then saves only WOFF2 files and a family/weight manifest. The exact CSS response, immutable source revision, URLs and licence/copyright texts are not retained. Font resolver may also use a Google Fonts CDN fallback; HLNA should avoid that by default.
- Reveal.js 5.1.0 is explicitly downloaded from a version-pinned jsDelivr URL. Preserve its MIT notice and record a digest.
- Root NOTICE has detailed voice model/runtime notices, including optional Nemotron model weights under NVIDIA Open Model License and CC-BY/CC0 training data. Any adopted model requires a model-specific manifest and terms review.
- The root NOTICE omits some bundled vendor libraries whose own headers identify their licences; HLNA must generate complete notices from the actual shipped payload.

The default asset recommendation remains: minimal system/local font set, no Buddy packs unless rights are established, Mermaid excluded until exact version/licence/hash is established, and a per-file allowlist with SHA-256 and notices.

Latest detailed asset audit commit: `71d5f57bee285b70b82300610c1224db49d55137`. No local commands are required.


## Remaining non-code payload review — 30 November 2026

The pinned non-code payload contains 18 bundled skills, 27 tool-guide directories and two WAV effects (`timer.wav`, `workflow.wav`). Sampled bundled skills identify Row-Bot as author, but their instructions are coupled to Row-Bot's tool names, memory actions and UI. Adapt only the workflows HLNA actually supports, preserve attribution/licence evidence, and ensure instructions cannot grant permissions. Include tool guides only for shipped capabilities. The two WAV files have no established creator/licence in the inspected notices; exclude or replace with original HLNA-created sounds.

Default payload policy now covers: no wholesale Buddy packs, 25-family font bundle, remote Google Fonts fallback, unverified Mermaid bundle, unknown-origin WAVs, or unrelated skill/tool-guide libraries. Retain only a reviewed allowlist with source, licence, notice and digest.

Latest audit commit: `7b67ece628b6c094bfa7d850bc60bafacd3f92a1`.


## Frontend reuse assessment — 30 November 2026

The pinned React frontend is also tightly coupled to the broader Row-Bot product protocol. `main.tsx` initializes Buddy, knowledge, proactive, access/native, PWA and workspace systems. Its API controller is about 230 KB, HTTP transport about 100 KB, and wire types about 70 KB, all tied to generated `client-platform/v1` contracts. The shell imports broad panel/state machinery.

Reuse isolated design-system primitives, accessibility/responsive layout patterns and components whose data contracts can be made HLNA-owned. Do not port the entire React client/API controller for the first chat slice unless we also choose to adopt its large backend protocol and routes. Build the first HLNA chat UI against a compact contract. The frontend's Geist packages are separate from the older 25-family Designer font bundle; if retained, preserve their OFL-1.1 licence/copyright files and verify built output.

Detailed evidence is in audit section 17. Latest commit: `46785a1afd058684966edc5e1b4dd0463987565f`.


## Next engineering checkpoint — import graph and payload governance (30 November 2026)

The next highest-value work is to convert the static module map into reproducible evidence before adopting source. Section 18 of the Windows payload/licence audit now records the per-capability import boundaries, the first-slice service graph, the exact import-graph roots, and the staged-payload manifest contract.

1. On the user's Windows clone, update the integration branch and confirm the pinned `upstream/row-bot` submodule is initialized at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
2. Generate a static import graph for the nine roots listed in audit section 18. Include direct/transitive internal imports, external distribution mapping, conditional imports and function-local imports. Keep the output deterministic and commit the generator plus compact report, not huge generated vendored data.
3. Run isolated import probes in a fresh environment against candidate modules. The full upstream all-extras environment is not acceptable proof of a minimal boundary.
4. Implement the staged-payload SHA-256/provenance manifest in report-only mode, then enforce that every staged file is mapped to a reviewed allowlist entry before packaging. Include fonts, icons, images, sounds, skills, guides, bundled JS, native binaries, models and generated assets.
5. Do not import upstream application code yet. Do not spend time on broad build/test cycles; only run targeted graph/probe/manifest checks needed to decide whether a narrow source extraction is viable.

**Current gate:** source adoption remains blocked. The static audit supports a thin HLNA-owned core; it does not yet establish exact import isolation, legal clearance, or a working runtime.


## Engineering execution checkpoint — static import graph tooling (3 December 2026)

A repository script now exists at `scripts/analyze_python_import_graph.py`. It uses Python's AST parser and does not import or execute Row-Bot modules. It indexes the pinned source tree, records import edges with source line and lexical scope, marks imports inside conditional/try blocks, resolves internal package modules, computes transitive closures for the nine audit roots, and records external top-level import names plus any installed-environment distribution mapping.

After syncing the integration branch and confirming the submodule is initialized at the pinned commit, run:

```powershell
py -3.13 .\scripts\analyze_python_import_graph.py
```

Expected outputs:
- `artifacts/import-graph/row-bot-import-graph.json`
- `artifacts/import-graph/row-bot-import-graph.md`

The script is static analysis only. Review parse errors and ambiguous relative imports; do not treat the report as proof of clean importability or runtime dependency closure. For useful distribution mapping, run it from the intended clean audit environment and reconcile names against the pinned lockfiles.

Then proceed to the isolated import probes for the smallest candidate modules, in a fresh environment. Do not install Row-Bot's full extras just to make imports pass. Keep each probe separate so failures identify missing dependencies rather than being masked by a broad environment.

The staged-payload provenance manifest remains the next parallel task. It should be report-only first, hash actual staged files, and fail only when switched to release-validation mode. No upstream application code has been imported, built, or runtime-tested by adding this static analysis script.


### Staged-payload manifest tooling

A report-first generator now exists at `scripts/build_payload_manifest.py`, with a blank reviewed-entry template at `packaging/payload-allowlist.example.json`. It hashes every regular staged file with SHA-256, records size and the provenance/licence/distribution fields from the allowlist, reports unmapped files and stale allowlist entries, and flags symlinks for manual review. The optional `--enforce` flag returns a failure when any file is unmapped, marked review, has invalid/missing required metadata, or has an allowlist entry that is not present in the stage.

Do not populate the allowlist by guessing licences or source origins. Copy the example to a working allowlist, add only evidence-backed entries, and run report-only first:

```powershell
Copy-Item .\packaging\payload-allowlist.example.json .\packaging\payload-allowlist.local.json
py -3.13 .\scripts\build_payload_manifest.py --root <STAGED_PAYLOAD_DIRECTORY> --allowlist .\packaging\payload-allowlist.local.json
```

After the manifest is reviewed and all entries are grounded, rerun with `--enforce` as a release gate. Replace the placeholder stage path with the actual staging directory; do not run against the repository root. The local working allowlist should not be committed until it has been reviewed for completeness and correctness.



## Import-graph interpretation and revised analyzer — 3 December 2026

The user's Windows run completed successfully with 865 modules indexed, 30,521 import edges and zero parse errors. The first report's all-scope closures (790 for `row_bot.app`; 674 for most candidate roots) include function-local, async-function, class and conditional imports. They are conservative potential-dependency closures, not eager import footprints.

A second calculation over the uploaded JSON, restricted to unconditional module-level imports, gives these preliminary counts:

| Root | All-scope potential | Unconditional module-level |
|---|---:|---:|
| `row_bot.app` | 790 | 81 |
| `row_bot.providers.ollama` | 674 | 6 |
| `row_bot.models` | 674 | 7 |
| `row_bot.threads` | 674 | 6 |
| `row_bot.agent` | 674 | 38 |
| `row_bot.tools` | 674 | 9 |
| `row_bot.knowledge_graph` | 674 | 4 |
| `row_bot.mcp_client.runtime` | 674 | 14 |
| `row_bot.voice.coordinator` | 1 | 1 |

The analyzer has been revised to emit both closure types and root-scoped external import summaries, separating standard-library/builtin names from third-party imports and identifying deferred/conditional imports. The first report's global distribution map was empty because it was generated with the general Python 3.13 interpreter, not a Row-Bot dependency environment; this does not mean the third-party imports are unused or absent from the lockfile.

Key preliminary findings:
- Ollama is a plausible narrow proof-of-fit candidate: six unconditional internal modules. Its tool round-trip probe lazily imports `httpx` and `row_bot.models`; do not make that probe a requirement for ordinary local chat.
- The model module's unconditional closure is seven modules; optional Ollama and provider-resolution imports need separate treatment.
- Threads has six unconditional internal modules but imports LangGraph's SQLite saver at module scope; prefer HLNA-owned SQLite history unless its thread features justify LangGraph.
- Agent (38 modules), MCP runtime (14 modules with LangChain Core/Pydantic), and knowledge graph (4 modules with NetworkX/NumPy) remain optional/advanced candidates, not default-core dependencies.
- Tools has nine unconditional modules but still centralizes registry policy; use an HLNA-owned minimal brokered registry for the first slice.
- Voice coordinator is a one-module, standard-library-only candidate for isolated review/adaptation. The pinned upstream root LICENSE is Apache-2.0; preserve applicable NOTICE material and confirm no module-specific third-party content before reuse.

A detailed record is in `docs/research/foundations/ROW_BOT_IMPORT_GRAPH_FINDINGS_2026-12-03.md`.

**Next user-side action:** pull the latest integration branch and regenerate the graph with the revised script:

```powershell
Set-Location "$HOME\Projects\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
py -3.13 .\scripts\analyze_python_import_graph.py
git status --short --branch
```

Send the regenerated Markdown and JSON reports. Then build only a disposable minimal Python 3.13 environment for the six-module Ollama boundary and run targeted import probes. Do not install all extras, download models, or import the full application. No Row-Bot source has been imported into HLNA and no runtime import probe has yet been performed.


## HLNA-owned code implementation — capability broker slice (3 December 2026)

The first application code now exists under `src/hlna/security/`. It is original HLNA-owned Python code, with no Row-Bot source copied into the application tree.

Implemented:
- Stable JSON-only action contracts and deeply immutable argument snapshots.
- Exact-match policy rules, bounded risk ceilings and default-deny behavior.
- One-time, short-lived, HMAC-authenticated approvals bound to the exact request fingerprint.
- Interactive-only approval; unattended Ask requests are blocked.
- SQLite decision journal with immutable-row triggers; raw arguments and targets are not stored.
- Focused unit tests for the authorization and audit invariants.

Important limitation: this is a trusted-host policy library, not an OS sandbox. Do not expose its approval method to models, skills, plugins, MCP servers or background agents. Do not enable shell/code execution or untrusted subprocesses until a real OS isolation backend passes negative tests. The code is not yet wired into Row-Bot's tool-dispatch surfaces or desktop UI.

### Windows validation requested

After pulling the latest branch, run:

```powershell
Set-Location "$HOME\Projects\Assistant_v2"
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

Send the complete test output. No dependency installation or model download is required for this test slice.

## Ollama provider proof-of-fit review — 3 December 2026

The pinned Row-Bot provider source has now been inspected at `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

- `row_bot.providers.ollama` is primarily model-family/capability/catalog metadata logic plus an optional native-tool round-trip probe. It is not a self-contained chat transport implementation.
- Its six-module unconditional closure includes provider catalog, capability, model, MiniMax and preset modules. Static analysis found no third-party module-level imports in this eager boundary, but that remains an approximation until a clean import probe is run.
- The optional upstream tool probe imports `httpx` and `row_bot.models` lazily. That broader model module is not required for the first ordinary-chat path.
- Row-Bot's root `pyproject.toml` base dependency list is far too broad for HLNA (FastAPI, multiple LangChain/provider SDKs, LangGraph, search integrations, NumPy and more). Do not inherit its base dependency profile or install its package.
- The pinned upstream lock contains `httpx 0.28.1`, with `anyio`, `certifi`, `httpcore` and `idna` as transitive dependencies. This is evidence that the upstream project already uses HTTPX, not a reason to import its runtime.

**Decision:** implement an HLNA-owned, narrowly scoped Ollama REST adapter rather than copy the upstream provider/catalog stack. Keep the initial interface to health/version, installed-model listing and chat streaming. Do not add model downloads, tool calling, cloud offload, image inputs, embeddings or provider catalog breadth to the first slice. Use a small async HTTP client only if the transport implementation and tests justify it; keep it inside the isolated project environment, never as a global install. Pin and audit the exact dependency set before enabling installation.

The current Ollama API contract documents `POST /api/chat`, message history, optional streaming, and a final completion record. Streaming responses use newline-delimited JSON. See the official API and streaming references:
- https://docs.ollama.com/api/chat
- https://docs.ollama.com/api/streaming

**Cancellation requirement:** the adapter must expose a cancellation path that closes the client-side stream promptly and does not leave a response reader running. The API documentation reviewed here does not establish a hard server-side cancellation guarantee, so that behavior must be tested against a local Ollama instance before being claimed.

**Next probe sequence:**
1. In a disposable Python 3.13 environment, import only the six-module upstream provider closure without installing the Row-Bot application or extras; record the exact missing imports, if any.
2. Separately probe the optional upstream tool-capability function; do not let its dependencies leak into normal chat.
3. Build the HLNA-owned HTTP adapter and tests against a mocked local API before requiring Ollama to be installed.
4. When the transport passes mocked tests, provide one grouped Windows setup command to install the minimal locked dependency and then check for an existing Ollama service. Only then decide whether Ollama installation is needed.
5. Keep voice coordinator source review/adaptation separate; voice is not part of the initial runtime profile.

No upstream source has been copied into `src/hlna`, no dependencies have been installed, and no live Ollama/model test has been run.


## HLNA-owned Ollama transport — first implementation slice (3 December 2026)

An initial provider adapter now exists under `src/hlna/providers/`. It uses only the Python standard library and implements loopback-only service version, installed-model listing and pull-based NDJSON chat streaming. A focused local HTTP-server test suite is in `tests/unit/test_ollama_client.py`; it requires no Ollama install, model download or third-party package.

The adapter is synchronous. The future desktop host must keep blocking reads off its UI/event-loop thread. Explicit stream close releases the client response, but prompt interruption of a blocked read and server-side generation cancellation remain unproven. Do not claim those behaviors until a live local Ollama test establishes them. Remote hosts, cloud routing, model downloads, tools, images and embeddings are deliberately excluded.

**Next user-side validation:** pull the latest integration branch and run:

```powershell
Set-Location "$HOME\Projects\Assistant_v2"
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

No dependency installation is needed. This validates the HLNA broker and provider protocol tests together, but does not establish live Ollama operation.


## HLNA-owned SQLite conversation history — 3 December 2026

An initial local persistence module now exists at `src/hlna/storage/conversations.py`, using only Python's standard library. It provides conversation creation, metadata/list retrieval, message append, chronological history retrieval and sequence-based pagination. Each message append and conversation activity timestamp update are atomic. The SQLite database uses WAL and FULL synchronous mode; access through one store instance is protected by a thread lock.

The store deliberately persists plain-text system/user/assistant messages only. It does not store credentials, attachments, tool arguments or tool results. The database is not encrypted by this module, so desktop-host OS data protection and clear local-storage UX remain release requirements. No provider/UI integration, search, retention cleanup or edit/delete API has been added.

**Windows validation requested:**

```powershell
Set-Location "$HOME\\Projects\\Assistant_v2"
git pull --ff-only origin integration/row-bot-v5.4.0
$env:PYTHONPATH = "src"
py -3.13 -m unittest discover -s tests/unit -v
git status --short --branch
```

Expected suite: 24 tests (18 existing plus 6 persistence tests). No dependency installation or Ollama model download is needed.
