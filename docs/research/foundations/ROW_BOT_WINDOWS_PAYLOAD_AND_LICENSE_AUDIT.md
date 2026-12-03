# Row-Bot v5.4.0 — Windows Payload and Distribution Audit

**Pinned source:** `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Audit date:** 30 November 2026  
**Status:** Static inspection of installer scripts, package metadata, payload manifest and asset declarations, plus one executed Windows lockfile-only licence inventory. No Windows build, package installation, runtime launch, binary inspection or installed-environment licence reconciliation has been performed. This document is not a legal opinion.

## 1. Executive result

The upstream Windows installer is a strong packaging pattern for HLNA: a per-user Inno Setup installer carries an embedded Python runtime, the application payload and a pre-installed dependency environment. It does not require Python, Node.js or Rust on the end-user machine. The source-build toolchain is separate and materially heavier.

The installer is **not yet cleared for HLNA adoption or redistribution**. The pinned release's all-extras Python export, separately deployed services, optional bridge, native wheels, downloaded browser/model assets and bundled static assets need an exact package-by-package and file-by-file compliance inventory. The upstream `LICENSE` and `NOTICE` alone are not enough.

## 2. Windows installer and payload facts

Inspected at the pinned commit:

- `installer/build_installer.ps1`
- `installer/row_bot_setup.iss`
- `installer/README.md`
- `scripts/app_payload_manifest.py`
- `src/row_bot/payload_trim.json`
- `pyproject.toml`
- `uv.lock`
- `requirements.txt`
- `src/row_bot/computer_use/cua_runtime_manifest.json`

### Build-machine requirements

- Windows x64 with Visual Studio Build Tools and the MSVC C++ x64 tools; the script compiles both the launcher and server host from C.
- Inno Setup 6 / `ISCC.exe`.
- Node.js **24.15.0** and an already-built frontend (`npm ci --ignore-scripts`, then `npm run build` in `frontend`).
- Python **3.13.2** on PATH with Tcl/Tk. The Tcl/Tk source interpreter must match the embedded Python patch version exactly.
- Network access during build to obtain the Python embeddable archive and `get-pip.py`, unless the build cache is already populated.

These are maintainer prerequisites, not end-user prerequisites.

### End-user install behavior

- Per-user install under `%LOCALAPPDATA%\Programs\Row-Bot`; no elevation is normally required.
- The installer contains the embedded Python runtime, application source, built React client, locked Python packages, launcher/server executables and version metadata.
- Python, Node and Rust are not required on a clean end-user machine.
- Ollama is optional; cloud providers are also supported upstream.
- WebView2 is a separate Windows runtime prerequisite and must be checked by HLNA's installer/preflight. The current upstream installer evidence does not remove that HLNA responsibility.
- Playwright Chromium is not in the standard installer. It is installed only after the user explicitly requests the browser runtime; optional local bundling adds roughly 735 MB.
- Kokoro TTS model/voice assets download on first use (upstream documentation estimates roughly 170 MB).
- SenseVoice Small is a separate explicit download (upstream documentation estimates roughly 940 MB).
- The CUA Driver is not bundled; upstream fetches a pinned platform archive only after its disclosure and explicit consent. HLNA must replace this path, not carry it forward.
- User data is outside the versioned install tree and is retained by uninstall. HLNA should preserve this separation and make data removal an explicit user choice.

### Payload construction

`scripts/app_payload_manifest.py` copies the `src/row_bot` package plus the `static`, `sounds`, `bundled_skills`, `tool_guides`, and `docs-site/docs` asset trees. It also includes root metadata/lockfiles and a runtime verification script. The built frontend is staged separately. Test directories, bytecode caches, Node modules and selected test/backup files are excluded.

`src/row_bot/payload_trim.json` removes package test suites, selected PyTorch build headers/share data, linker/debug files, unused Google API discovery documents and pip console launchers. It explicitly retains `.dist-info` metadata so package RECORD/METADATA and licence files remain available. The trim process also compiles deterministic bytecode for runtime imports.

The package payload is therefore broader than a minimal chat client: it carries providers, agents, channels, MCP, plugins, skills, developer/designer functions, learning code, document ingestion, local embeddings and voice integration code. Feature richness is valuable, but packaging every optional wheel is not automatically optimal for HLNA's install profile or compliance burden.

## 3. Dependency scope and licence status

### Executed preliminary inventory — Windows, 30 November 2026

The updated scanner completed successfully with:

```powershell
py -3.13 .\scripts\audit_dependency_licenses.py --root . --out .\artifacts\licence-audit
```

It generated 2,596 package records across seven path-derived scopes:

| Scope | Records |
|---|---:|
| Desktop frontend | 414 |
| Documentation site | 1,289 |
| Optional learning engine | 152 |
| Optional WhatsApp bridge | 117 |
| Separate install-count service | 159 |
| Separate Railway relay service | 159 |
| Upstream desktop runtime | 306 |

Status counts: 2,062 `declared-license-needs-verification`; 73 `human-review-required`; 458 `locked-not-reconciled-to-environment`; and 3 `unknown-license`.

This was intentionally a lockfile-only run: no installed Python environment was supplied. The 458 unreconciled records are therefore not evidence of missing packages. The npm records use package-lock metadata only. The scanner does not inspect actual licence texts, wheel/sdist contents, native DLLs, fonts, media, models or arbitrary bundled assets. Scope labels are inferred from paths and require review. The generated report remains local evidence and has not been committed. This inventory is not a licence compatibility determination.


### Python

- `pyproject.toml` declares Python `>=3.12,<3.14`.
- The root dependency list includes FastAPI/Starlette/Uvicorn, LangChain/LangGraph, provider SDKs, search integrations, scheduling, keyring, desktop UI support and general utility packages.
- Optional groups include `voice`, `designer`, `browser`, `channels`, `mcp`, `developer`, `local-embeddings`, `media`, and `all`.
- The Windows installer installs generated `requirements.txt`; the release audit identifies this as an export from `uv.lock` using `uv export --locked --all-extras`. Therefore the Windows bundle is an all-extras environment, not just the base dependency set.
- `uv.lock` contains 306 pinned Python package records. It does not itself provide complete per-package licence expressions and licence texts.
- The Inno Setup preprocessor explicitly requires packages including `torch`, `sentence_transformers`, `transformers`, `langchain_huggingface`, multiple cloud provider SDKs, MCP and YouTube packages. This confirms that the standard Windows payload includes substantial optional capability families.
- Exact licence status for all 306 pinned Python distributions, their wheels, bundled native libraries and licence files remains **OPEN**. The existing scanner has not been run against the exact staged Windows runtime and is preliminary only.

### Native libraries and binary wheels

The Windows payload includes native Python extensions and platform libraries through packages such as PyTorch/torchaudio, ONNX Runtime, FAISS, Pillow, OpenCV, PyAV, sherpa-onnx, tokenizers and other transitive wheels. A Python package's top-level licence is not enough: the actual wheel contents, bundled DLLs, third-party notices and redistribution terms must be inventoried. Retain upstream `.dist-info` metadata, then independently inspect wheel notices and native binary dependency reports from the staged Windows environment.

### Frontend

The pinned frontend lockfile contains 414 dependency records, each with a declared lockfile licence. Recorded declarations include MIT, Apache-2.0, ISC, BSD-2-Clause/3-Clause, BlueOak-1.0.0, MIT-0, MPL-2.0, OFL-1.1 and CC-BY/CC0. The earlier source audit identifies the MPL packages as accessibility/test tooling, the CC-BY package as `caniuse-lite`, and OFL packages as Geist fonts. These declarations still need reconciliation against actual package licence files and the built frontend's retained assets.

### Separate Node projects

- `services/install-count/package-lock.json`: collector service; remove the feature and service rather than shipping it.
- `services/railway-relay/package-lock.json`: separate relay service; not presumed part of the local desktop payload. Keep excluded unless a deliberate, separately reviewed remote-service feature is approved.
- `src/row_bot/channels/whatsapp_bridge/package-lock.json`: optional WhatsApp bridge. Its lock includes GPL-3.0 `libsignal` and LGPL-3.0-or-later Sharp/libvips components. Keep it out of the default desktop distribution. If HLNA ever offers it, make it an explicitly separate optional component with its own notices and legal review, or replace/remove it.

### Models, datasets and downloaded assets

The upstream NOTICE declares or references, among other items:

- MIT: Moonshine Base model, Silero VAD weights, Chart.js and related packages.
- BSD-2-Clause: Smart Turn weights, Pipecat resampler and related voice components.
- Apache-2.0: sherpa-onnx, Kokoro v1.0, wake-word model/code and related components.
- NVIDIA Open Model License: Nemotron Speech Streaming 0.6B.
- CC BY 4.0: LibriTTS-R and LibriSpeech training data.
- CC0: Freesound clips in MS-SNSD.
- LGPL-2.1: num2words.
- Optional FFmpeg download: GPL-3.0-or-later on Windows/Linux.

The NOTICE is an upstream declaration, not proof that every model file, voice, dataset-derived file or current download endpoint has been independently verified. Do not bundle or automatically fetch FFmpeg, NVIDIA-licensed model weights, dataset-derived assets or any other model until the exact asset, version, source, licence and use/distribution conditions are recorded. Model access/download must be an explicit user action with a clear size and terms notice.

### Measured asset inventory at the pinned Git tree

A recursive Git tree query against the exact pinned commit reports the following tracked payload-source assets (Git blob sizes; not a measured installed/installer size):

| Payload source tree | Files | Tracked bytes | Notes |
|---|---:|---:|---|
| `static/` | 178 | 33,026,401 | UI assets, fonts, buddy art, vendor JS/CSS |
| `static/buddy/` | 81 | 25,769,247 | 20 built-in buddy packs plus README; art/patch PNGs dominate |
| `static/fonts/` | 87 | 3,064,784 | 86 WOFF2 files across 25 families plus manifest |
| `static/pages/` | 4 | 221,698 | Includes Chart.js licence text |
| `sounds/` | 2 | 127,978 | Timer and workflow WAV files |
| `bundled_skills/` | 18 | 76,571 | Markdown skill instructions |
| `tool_guides/` | 27 | 83,683 | Markdown tool guides |
| `docs-site/docs/` | 119 | 848,175 | MDX documentation |

These sizes are source-tree totals and overlap: `static/buddy/`, `static/fonts/`, and `static/pages/` are already included in `static/`. The numbers do not include Python wheels, frontend bundles, or the rest of the runtime.

The font manifest enumerates 25 families: Inter, Roboto, Open Sans, Lato, Montserrat, Poppins, Raleway, Nunito, Source Sans 3, Work Sans, DM Sans, Plus Jakarta Sans, Merriweather, Playfair Display, Lora, PT Serif, Libre Baskerville, Orbitron, Bebas Neue, Oswald, Anton, Space Grotesk, Fira Code, JetBrains Mono and IBM Plex Mono. The manifest does not identify licence versions or copyright holders. Each family must be tied to its exact upstream font release and OFL/other licence text before redistributing all 86 files.

The 20 buddy packs account for about 25.8 MB of tracked static content. Their README says 14 packs introduced in v5.3.4 were painted with an image model and manually cleaned/rigged. This is useful provenance but not a substitute for confirming authorship/rights and recording the source-generation history for the complete set.

The two WAV sound files, 18 bundled skills, 27 tool guides, favicon, screenshots and remaining images also lack a complete per-file source/licence register in the inspected payload manifest. Treat them as unresolved content assets, not automatically cleared first-party content.

Static vendor files include `mermaid.min.js`, `vis-network.min.js`, Reveal.js assets and Chart.js. An adjacent MIT licence file exists for Chart.js; equivalent exact licence/provenance evidence still needs to be associated with the other bundled vendor files. The `static/pages/chart.js-LICENSE.md` file is positive evidence that some notices are kept adjacent, but the presence of one notice does not clear the others.

### Fonts, icons, sounds, skills and static content

The payload includes a large font manifest (Inter, Roboto, Open Sans, Lato, Montserrat, Poppins, Raleway, Nunito, Source Sans, Work Sans, DM Sans, Plus Jakarta Sans, Merriweather, Playfair Display, Lora, PT Serif, Libre Baskerville, Orbitron, Bebas Neue, Oswald, Anton, Space Grotesk, Fira Code, JetBrains Mono and IBM Plex Mono), plus icons, sounds, bundled skills, tool guides, screenshots and docs-site assets.

The manifest lists filenames but is not a licence manifest. The individual font families/weights, icon sets, sounds, screenshots, bundled skills and documentation images must be mapped to their source and licence/attribution. Do not assume a font's common upstream licence from its family name. Keep the payload inventory as a required pre-import task.

## 4. HLNA inclusion policy proposed from the evidence

| Component | HLNA disposition |
|---|---|
| Core app, UI, local chat, agent orchestration, memory, task system | Retain for proof-of-fit; review exact dependencies |
| Local Ollama/provider support | Retain; local-first default and no automatic model download |
| MCP/plugins/skills | Retain behind default-deny capability broker, exact package review and explicit activation |
| Browser automation | Retain as optional, user-installed browser runtime; explicit browser permission |
| Voice | Keep optional and lazy-loaded; model downloads separately consented |
| Local embeddings | Keep optional or progressive install; disclose model size and terms |
| Designer/media features | Keep modular; include only if dependencies/asset licences clear |
| Messaging channels | Off by default; require separate setup and permission; no background activation |
| WhatsApp bridge | Exclude from default distribution pending GPL/LGPL isolation and compliance review |
| Install-count service/feature | Remove completely, including API, UI, tests, CI/deployment and collector |
| CUA Driver | Remove runtime manifest/download/client/telemetry/disclosure path; replace with HLNA-owned OS adapters |
| FFmpeg | Exclude from default bundle; no automatic GPL download |
| Learning training engine | Keep out of default runtime; optional developer/advanced feature with separate dependency environment |

This policy is a starting packaging boundary, not a feature cut list. Keep capability code where its licence is acceptable, but make expensive or network-using services lazy and consent-based.

## 5. Remaining evidence required before licence clearance

1. Build a clean Windows dependency environment from the exact lock and intended HLNA feature profile; export installed package names, versions, METADATA, licence expressions, classifiers and licence files.
2. Reconcile all 306 root Python lock records to exact PyPI release metadata and wheel/sdist contents. Resolve missing, custom, ambiguous and copyleft entries manually.
3. Enumerate every native DLL/PYD and map it to its wheel and third-party notices. Generate a binary dependency report from the staged Windows payload.
4. Audit all frontend and nested Node lockfiles against installed package licence files; explicitly exclude unrelated services from the desktop payload.
5. Generate a recursive payload file inventory and SHA-256 manifest. Map fonts, icons, images, sounds, skills, guides and docs assets to provenance/licence.
6. Create a separate model/voice/data inventory with exact model revision, download URL, checksum, licence, attribution, use restrictions and redistribution status.
7. Confirm the Inno Setup file list and release artifact contents against the staged payload; no unexpected runtime, service or model may enter the installer.
8. Preserve Row-Bot LICENSE/NOTICE and all applicable component notices in source and binary packages. Mark every modified upstream file and provide corresponding source/offer information where a licence requires it.
9. Run the scanner in the exact staged environment and review all non-clear statuses. The current scanner is a first-pass aid, not a release gate by itself.

## 6. Audit tooling caveats

The current `scripts/audit_dependency_licenses.py` has been improved to label lockfiles by distribution scope, distinguish lock-only evidence from an explicitly selected installed Python environment, accept one or more `--python-site-packages` paths tied to an explicit `--python-scope`, optionally filter lockfiles by `--scope`, and report locked/installed version mismatches. This prevents one environment from being incorrectly compared against unrelated nested Python projects. It remains an evidence collector, not a licence verifier. Remaining limitations:

- The scanner reads package metadata from site-packages paths explicitly supplied with `--python-site-packages` and requires the matching `--python-scope`; without those options, Python lock entries are marked `locked-not-reconciled-to-environment`. Only the selected scope is reconciled. Use a disposable clean environment matching that target payload, not the developer's unrelated global interpreter.
- Scope labels are inferred from repository path names. Review them, especially for newly added nested projects; scope labels are not proof that a dependency is bundled.
- Lockfile metadata is not the actual licence text. The tool does not currently retrieve or verify PyPI metadata, wheel contents, hashes, native DLLs, assets, fonts, model terms or NOTICE files.
- It reports generic declared-metadata statuses for most non-copyleft identifiers; these are not verified SPDX expressions or legal compatibility decisions.
- It does not evaluate uv optional-extra resolution, wheel hashes/contents, actual licence texts, native DLL dependencies, or whether a package is imported/included by the staged payload.

Next improvement: reconcile lock entries to the actual uv resolution for the selected extra profile, capture wheel hashes and package licence-file contents, and join that evidence to the final payload manifest. Keep **bundled**, **downloaded-on-demand**, **separate service**, and **not shipped** as a separate distribution disposition rather than inferring them from lock scope. Do not present an aggregate “all clear” result based on metadata alone.

### Scanner invocation examples (not executed yet)

Lockfile-only inventory across all discovered scopes:

```powershell
py -3.13 .\scripts\audit_dependency_licenses.py --root .
```

Reconcile only the pinned upstream desktop runtime against a disposable, target-matched environment (replace the placeholder with that environment's actual site-packages directory):

```powershell
py -3.13 .\scripts\audit_dependency_licenses.py --root . --scope upstream-desktop-runtime --python-scope upstream-desktop-runtime --python-site-packages <target-site-packages-path>
```

Do not point the scanner at a random global Python installation. Do not combine unrelated environments under one `--python-scope`. The command creates preliminary JSON/Markdown evidence under `artifacts/licence-audit`; it does not inspect wheel archives or certify licences.

## 7. Current gate decision

**Windows packaging architecture: suitable as a reference.**  
**HLNA payload scope: must be deliberately reduced/partitioned.**  
**Third-party licence audit: NOT COMPLETE.**  
**Source adoption: NOT CLEARED.**  
**Windows build/runtime baseline: NOT EXECUTED in this session.**

The next safe step is to finish the payload/asset register and prepare a clean, minimal Windows proof environment. Do not run the upstream all-extras installer or import the full source into the HLNA app tree merely to see whether it builds.


## 8. Vendor asset provenance — focused follow-up (30 November 2026)

A second inspection of the exact pinned Git tree and the bundled vendor file headers narrowed the static-vendor evidence:

| Bundled file | Pinned-tree size | Evidence found | Current disposition |
|---|---:|---|---|
| `static/vis-network.min.js` | 688,911 bytes | File header identifies vis-network 9.1.9 and states dual licensing under Apache-2.0 or MIT; embedded core-js 3.33.0 provenance/license URL is also present in the bundle | Preserve both applicable notices; inspect the complete bundle and exact upstream package release before redistribution |
| `static/reveal/reveal.js` | 107,670 bytes | File header identifies reveal.js 5.1.0 and MIT; copyright identifies Hakim El Hattab | Preserve MIT notice and verify associated CSS/assets and exact source release |
| `static/pages/chart.umd.min.js` | 208,522 bytes | Adjacent `static/pages/chart.js-LICENSE.md` contains the Chart.js MIT grant and copyright | Keep the adjacent notice in every distribution containing Chart.js |
| `static/mermaid.min.js` | 2,963,890 bytes | File is present; the content fetch endpoint rejected this large minified file, so its header/version/license could not be independently read in this pass | **UNRESOLVED**; identify exact Mermaid version/build and include its complete applicable notices before shipping |

The pinned tree contains exactly one path matching the common licence/notice filename patterns within `static/`: `static/pages/chart.js-LICENSE.md`. That is not evidence that the other vendor libraries are unlicensed; it means their notices are not stored under an obvious adjacent filename in the inspected asset tree. Retrieve exact upstream source distributions and notices or replace the bundles with reproducibly generated assets whose source/version/licence are pinned.

The font manifest was read directly. It maps 86 WOFF2 files to 25 family names and weights but carries no source URLs, release versions, copyright holders, or licence text. Family-level assumptions (for example, assuming all files with familiar names are OFL) are insufficient. Record exact upstream font release and licence for every family, then hash-match the bundled WOFF2 files to the source files. The same hash/provenance requirement applies to the two WAV files and all image/icon assets.

The buddy README provides additional first-party process detail: 14 named packs added in v5.3.4 were painted using an image model, rigged by the repository's build tooling and manually cleaned; it does not document the provenance or rights chain for every pack in the set. Treat this as a partial provenance statement, not blanket clearance.

### Payload-manifest consequence

Do not reduce the compliance task to scanning lockfiles. Before any import or release, the staged payload needs a generated file-level manifest with at least: relative path, byte size, SHA-256, origin category (upstream source, generated, vendored, downloaded, user-created), upstream project/release/commit, exact licence identifier and notice path, modification status, and distribution disposition (bundled, optional download, separate service, or excluded). Entries without sufficient evidence must remain blocked from distribution.

The Git-tree measurements above remain source-tree facts only. The manifest must be generated from the exact staged Windows payload after the selected feature profile is built.


## 9. Pinned telemetry and outbound-reporting removal map (30 November 2026)

This section is based on the exact pinned commit's source files, not a search result from the moving upstream default branch.

### First-party install counting

`src/row_bot/install_count.py` is a complete opt-out install-count subsystem, not merely a UI preference. At the pinned revision it defines the collector as `https://row-bot-count.row-bot.workers.dev`, is enabled by default when the collector URL is configured, generates a random persistent installation identifier and deletion secret, and schedules a ping at first start and then approximately daily. The ping body is documented in the source as schema, random install ID, app version and OS. It stores state in `install_count.json` and supports a delete request.

HLNA's no-telemetry requirement means **do not ship this subsystem**. Setting `ROW_BOT_INSTALL_COUNT=0` is not an adequate final solution: it leaves the feature, collector address, state, UI, API/contracts and service code in the product. Remove it end-to-end from the HLNA fork:
- runtime module and startup/scheduler wiring;
- client-host API, protocol contracts and generated schemas;
- settings UI, state/query hooks and browser tests;
- subsystem/API tests and fixtures;
- `services/install-count`, migrations, deployment configuration and related secrets/workflows;
- privacy documentation, release notes and generated docs that promise or describe the feature;
- any install-count fields in diagnostics, snapshots or support exports.

Keep a removal record so future upstream merges cannot silently reintroduce the feature. A negative outbound-network test should verify no request to the collector and no creation of `install_count.json`.

### CUA Driver telemetry

At the pinned revision, `src/row_bot/computer_use/cua_runtime_manifest.json` pins Cua Driver 0.20.0, an external release archive for Windows x64/ARM64 and macOS, its hashes, the endpoint `https://eu.i.posthog.com/capture/`, and a telemetry category allowlist. `src/row_bot/computer_use/readiness.py` contains a disclosure flow requiring acknowledgement before invoking the executable. That disclosure is transparent but does not meet HLNA's no-telemetry policy.

Do not carry the CUA Driver runtime manifest, installer/downloader, executable resolution, telemetry disclosure acknowledgement or CUA-specific service calls into HLNA. Replace the integration with HLNA-owned platform adapters behind the single default-deny capability broker. Keep the *computer-use capability* as a product requirement; remove this specific driver and its outbound telemetry path. Verify the replacement does not introduce another helper daemon with undisclosed reporting.

### Other runtime telemetry controls found

- `src/row_bot/onnxruntime_telemetry.py` explicitly disables ONNX Runtime telemetry events before the voice stack creates sessions. Preserve and test this defense; do not mistake it for a global telemetry switch.
- The learning/training subsystem contains its own environment switches for model-hub/trainer reporting. Keep the learning engine out of the default environment and retain its explicit opt-out switches if the optional feature is later adopted.
- The documentation/marketing website contains analytics/contact handling, but it is not part of the desktop app payload manifest. Keep the desktop app build isolated from the website and ensure no website analytics script is copied into the app bundle.

### Removal verification

Before source adoption, use a pinned-source search and a built-payload scan to show:
1. no install-count module/API/contracts/UI/service or scheduled job remains;
2. no CUA Driver URL, PostHog endpoint, CUA archive downloader or disclosure gate remains;
3. no analytics/error-reporting SDK or hidden startup network call is present in the desktop app;
4. ordinary local model/provider requests remain functional and go only to the user-selected provider;
5. no `install_count.json` is created and no network request is emitted during idle startup.

A static string search is only a locator; verify call paths and observe network behavior in the Windows proof run.


## 10. Windows lockfile inventory — review of flagged records (30 November 2026)

The first Windows lockfile-only report was reviewed by status and scope after generation. The user ran the report from the repository's pinned integration branch; the working tree was clean after generation.

### Unknown licence metadata

Three records are marked `unknown-license`:

| Scope | Package | Locked version | Finding |
|---|---|---:|---|
| documentation-site | eval | 0.1.8 | No licence expression in the lock metadata |
| documentation-site | format | 0.2.2 | No licence expression in the lock metadata |
| documentation-site | require-like | 0.1.2 | No licence expression in the lock metadata |

All three are classified under the documentation-site scope. They are not evidence of an unknown-licensed desktop dependency. Verify the scope mapping and keep the docs-site dependencies out of the desktop payload. If any are later reused by the app, resolve their exact package source and licence before inclusion.

### Human-review records

The report marks 73 package records as `human-review-required`. These are records, not necessarily 73 unique packages: platform-specific Sharp/libvips and Lightning CSS packages repeat across separate Node projects.

| Scope | Flagged package families | Review reason / disposition |
|---|---|---|
| desktop-frontend | `@axe-core/playwright`, `axe-core` (MPL-2.0); `@fontsource-variable/geist`, `@fontsource-variable/geist-mono` (OFL-1.1); `caniuse-lite` (CC-BY-4.0) | Determine which are build/test-only versus retained in the production frontend. Preserve the exact MPL/OFL notices if distributed; review the CC-BY attribution requirement if the database is included in the shipped product. Do not infer production inclusion from the lockfile alone. |
| optional-whatsapp-bridge | `libsignal` (GPL-3.0); Sharp/libvips platform packages (LGPL-3.0-or-later or compound expressions) | Keep the bridge excluded from the default HLNA desktop distribution. GPL/LGPL obligations and native-library redistribution details require separate review if this optional bridge is ever adopted. |
| separate-install-count-service | Sharp/libvips platform packages (LGPL-3.0-or-later or compound expressions); Lightning CSS platform packages (MPL-2.0) | This is a separately deployed collector project slated for complete removal. Its lockfile must not be treated as part of the HLNA desktop dependency set. |
| separate-railway-relay-service | Sharp/libvips platform packages (LGPL-3.0-or-later or compound expressions); Lightning CSS platform packages (MPL-2.0) | This is a separate relay service, not part of the local desktop payload. Keep excluded unless a separately reviewed remote-service feature is approved. |

The mixed Sharp WASM expressions must be read from their exact package metadata and licence files; the abbreviated console output is not sufficient to interpret every conjunctive licence expression. Likewise, package-level MPL/LGPL identifiers are screening signals, not proof that a given package is copied into the installer.

### Interpretation and next gate

- The 2,062 `declared-license-needs-verification` records are metadata declarations requiring evidence review; this status does not mean the packages are incompatible or that 2,062 separate legal issues exist.
- The 458 `locked-not-reconciled-to-environment` records are expected for this lockfile-only run. No installed Python site-packages environment was supplied, so this is not evidence of missing or broken packages.
- The 1,289 documentation-site records and the separate service/bridge records must remain outside the desktop distribution boundary unless an explicit architecture decision changes that.
- The immediate desktop review should focus on the production dependency graph and built frontend contents, then reconcile only the intended desktop profile against a clean staged environment. Preserve notices for every package and asset actually redistributed.
- Do not remove a package merely because its licence is MPL, OFL, CC-BY or LGPL. First establish whether it is shipped, whether it is modified, and what exact notice/source obligations apply. Do not include GPL-3.0 `libsignal` in the default product without a deliberate architecture and legal review.

**Gate remains unchanged:** the lockfile inventory is useful preliminary evidence, but it does not clear the upstream source or installer for adoption.


### Frontend flagged-package reconciliation against the pinned manifest

A follow-up read of `frontend/package.json` and the exact pinned `frontend/package-lock.json` at `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1` resolved the production/development distinction for the flagged frontend entries:

| Package | Version | Root declaration / lock evidence | Distribution implication |
|---|---:|---|---|
| `@axe-core/playwright` | 4.13.0 | Root `devDependencies`; lock entry `dev: true` | Development/browser accessibility testing dependency; not expected in the production frontend dependency install |
| `axe-core` | 4.13.0 | Transitive lock entry `dev: true` | Development/test dependency through the accessibility test tooling; not expected in the production frontend dependency install |
| `caniuse-lite` | 1.0.30001810 | Transitive lock entry `dev: true`, reached through dev-only Browserslist; lock entry `dev: true` | Build-tool metadata; not expected in the production frontend dependency install |
| `@fontsource-variable/geist` | 5.3.0 | Root `dependencies`; lock entry is not marked dev | Production frontend dependency; preserve its exact OFL-1.1 licence and copyright/metadata files |
| `@fontsource-variable/geist-mono` | 5.3.0 | Root `dependencies`; lock entry is not marked dev | Production frontend dependency; preserve its exact OFL-1.1 licence and copyright/metadata files |

This is a lockfile/manifest classification, not an inspection of the built bundle or a proof of which font files are copied into it. The final production build should be checked to confirm the actual retained Geist files and accompanying OFL notices. The MPL/CC-BY flagged frontend entries are development-only according to the pinned npm manifest/lock metadata; this substantially narrows the production frontend review, but does not replace a built-artifact check.


## 11. Python runtime profile and installer consequence (30 November 2026)

A direct read of the pinned `pyproject.toml`, `requirements.txt`, `scripts/export_locked_requirements.py`, `scripts/verify_runtime_dependencies.py`, `installer/build_installer.ps1`, and `installer/row_bot_setup.iss` establishes an important packaging fact:

**The standard Windows installer installs every optional Python extra.** This is not merely a lockfile observation. The generated requirements exporter explicitly runs `uv export --locked --all-extras --no-dev`; the installer installs that generated file, then runs `verify_runtime_dependencies.py all`. Consequently the shipped Python environment includes voice, designer, browser, channels, MCP, developer, local embeddings and media dependency families together.

### Confirmed contents of the all-extras profile

The generated Windows requirements include, among many other packages:

- Voice/audio: `faster-whisper`, `funasr`, `modelscope`, `torch`, `torchaudio`, `kokoro-onnx`, `pipecat-ai`, `sherpa-onnx`, `ctranslate2`, audio processing and ONNX dependencies.
- Local embeddings: `faiss-cpu`, `sentence-transformers`, `transformers`, `tokenizers`, `huggingface-hub`, `scikit-learn`, `scipy`, and PyTorch.
- Designer/media: `fpdf2`, `python-pptx`, `python-docx`, `pandas`, `plotly`, `kaleido`, `opencv-python`, `av`, `openpyxl`, `xlrd`, `pypdf`, and `markdown2`.
- Browser: Playwright Python package (Chromium itself is not bundled by default; the user is prompted to install/download a browser runtime when invoking browser automation).
- Channels: Telegram, Slack, Twilio, Discord and pyngrok packages.
- MCP and developer extras: MCP adapters and Windows pywinpty.
- The base dependency set itself also includes multiple hosted-provider SDKs, LangChain integrations, search clients, Google community/Gmail integration, and desktop/system packages.

The pinned Windows requirements export also selects the PyTorch CPU index and CPU wheel on the Windows x64 condition. This is a useful privacy/resource choice relative to a GPU-linked PyTorch build, but it does not make the all-extras environment lightweight. No installed-size or installer-size measurement has been performed, so none is claimed here.

### What the installer does

The Windows script installs the locked all-extras requirements into embedded Python, validates every runtime group with the `all` verifier, stages the application payload, trims selected test/header/debug files, compiles bytecode, and passes the app plus embedded Python tree to Inno Setup. The Inno Setup script is per-user and requires no elevation in the normal path. It has no welcome/feature-selection pages, and its `[Run]` section starts the app when installation completes. The standard package excludes Playwright Chromium, but the Python package itself remains installed.

This gives Row-Bot a proven *self-contained installer pattern*, but its current standard profile is not a good default payload for HLNA's local-first, resource-efficient target. In particular, installing model/voice/embedding frameworks before the user requests those features adds dependency surface, native binaries, update burden, disk footprint and licence-review work. The current all-extras default also makes the word "optional" misleading from the end-user's installed-product perspective.

### Recommended HLNA packaging profile

Do not adopt the all-extras requirements export unchanged. Preserve the useful architecture—embedded interpreter, pinned lock, deterministic staging, runtime import verification, trim rules, and per-user installer—but create explicit install profiles:

1. **Core desktop (default):** app server, local Ollama/provider path, basic orchestration, persistence, permissions, scheduler and only the packages required for the first-run experience. Remove or defer hosted-provider SDKs and integrations not needed by the selected product scope rather than assuming every upstream integration belongs in core.
2. **MCP/tools (optional):** install only when the user enables the capability; require broker permissions per server/tool.
3. **Voice (optional):** lazy install the runtime and separately consent to each model/voice download with size, source and licence displayed.
4. **Local embeddings (optional):** offer a separately installed local indexing/model pack; do not install PyTorch/Transformers/FAISS in the base app if the default memory/search path does not require them.
5. **Browser (optional):** keep browser automation package/runtime out of the default profile and install on explicit enablement.
6. **Documents/media (optional):** add only the readers/exporters the user activates; separate document parsing from heavyweight image/video processing.
7. **Messaging integrations (optional and isolated):** separate channel adapters from the core; no relay/tunnel service or background connection without explicit configuration and permission.
8. **Developer/learning features (excluded from consumer default):** keep training, code-development helpers and their environments outside the standard end-user install.

A profile must be an actual locked resolution, not a requirements file created by manually deleting lines from the all-extras export. Generate and commit profile-specific lock/export artifacts, verify imports for each profile, and produce an SBOM/licence inventory from the staged output. Shared transitive dependencies should be deduplicated by the resolver. Optional packs need their own versioning, hashes, rollback behavior and uninstall path.

### Design constraints for HLNA

- The default installer must not download models, browser engines, embeddings or voice assets.
- First launch should explain optional capabilities and their approximate download sizes before any install or network fetch.
- Every optional pack must be installable/removable independently without breaking core chat or user data.
- The app should request only provider connectivity the user selected; no analytics, install counting or background telemetry.
- Keep model weights and user data outside the immutable application version directory.
- Verify idle startup offline: core UI and local Ollama connection setup should work without optional packages or network calls.
- Build and validate Windows and Linux/CachyOS profiles from the same explicit feature matrix, while allowing platform-specific wheels and adapters.

### Decision

**Reuse the upstream installer/staging architecture as a reference; do not reuse its all-extras dependency profile as HLNA's default.** The next proof-of-fit should identify the minimum Python packages imported by the core startup/chat path, then build one clean core-only environment and add optional groups incrementally. Do not attempt the all-extras installer as the first runtime experiment.


### Core startup is not yet a minimal dependency boundary

The pinned application entry points add a second reason not to equate upstream's `core` label with HLNA's eventual minimal runtime:

- Root `app.py` is a small wrapper that executes `row_bot.app`.
- `row_bot.app` imports and wires the FastAPI server, models, memory extraction, dream cycle, tasks, channels, voice coordinator, access/mobile routes, integrations and lifecycle services. Several optional services are imported lazily during startup, but the application is still a broad integrated runtime.
- `row_bot.startup_imports.warm()` deliberately imports `row_bot.knowledge_graph`, `row_bot.mcp_client.runtime`, and `row_bot.tools` serially before other workers. This avoids import races, but makes the MCP runtime and the tools package part of the shared startup warm-up.
- `row_bot.tools.__init__` registers 38 modules in its `_CORE_TOOL_MODULES` list. That list includes Gmail, Calendar, Outlook, YouTube, X, image/video generation and editing, shell, custom tool building, filesystem, document, memory and task tools. It then attempts a further optional list for charts, MCP, Developer, Designer, Browser and Computer Use.
- The app startup path still calls `row_bot.install_count.start()` and later stops that module at shutdown; this is direct evidence that the telemetry removal must edit both startup and shutdown call sites, not only delete the module.
- `row_bot.voice.coordinator.VoiceSessionCoordinator` is imported and instantiated at module import time. Whether that import pulls heavy native dependencies must be established by tracing the coordinator's import graph; do not assume it is harmless because model downloads are lazy.

The existing verifier's `core` group is also broad: it explicitly checks LangChain integrations for Google/Gmail, Ollama, OpenAI, Anthropic, Google GenAI, OpenRouter and xAI; multiple search clients; NetworkX; scheduling; desktop tray/webview; and other utilities. The installer then verifies `all`, which adds the optional families.

**Proof-of-fit implication:** a genuinely small HLNA core requires more than changing `uv export --all-extras` to a base export. We must first define the exact HLNA default capability set, then narrow the tool registry and startup import graph so unused integrations are not imported or required. Keep optional tools discoverable and installable behind capability packs. Use import-time tracing and a clean target environment to discover the true transitive requirements; do not derive the final core lock solely from static top-level declarations.


## 12. Packaged static assets: confirmed inclusion and rights-evidence gaps (30 November 2026)

The exact pinned `scripts/app_payload_manifest.py` resolves an important uncertainty: the desktop package copies the complete `static/` directory into its application payload, excluding only bytecode. This is not just repository cruft. The packaged app therefore includes the following static material unless HLNA deliberately narrows the manifest:

### Fonts

- `static/fonts/manifest.json` enumerates 25 font families and 86 WOFF2 files (87 files including the manifest), approximately 3.06 MB in the scanned checkout.
- The manifest records family, weight and filename only. It does not identify upstream source versions, per-family copyright holders, licence identifiers, or licence/notice file paths.
- The font folders inspected contain the WOFF2 files; the static font inventory does not currently provide a consolidated licence bundle.
- Treat the fonts as **distribution hold pending provenance and notice completion**. Identify each exact upstream font release and licence, preserve the associated copyright/notice text in a shipped third-party notices directory, and verify the exact files retained in HLNA's production UI. Do not assume a family is cleared solely because its commonly distributed upstream version is open-licensed.

### Buddy character packs

- `static/buddy/builtins/` contains 20 built-in packs, including art, rig data and optional expression patches. The directory README documents that 14 packs introduced in v5.3.4 were painted using ChatGPT GPT Image 2, rigged by the project's pack builder, and manually cleaned; it describes their generation workflow but does not include an asset-by-asset provenance/rights register or an explicit redistribution grant.
- The other six packs' source provenance is not fully established by that README.
- Since the whole `static/` tree is packaged, all packs are currently included by default. HLNA should not blindly inherit these characters. Either exclude the packs and create original HLNA art, or obtain a complete provenance and redistribution-rights record for each retained pack, including source files, edits, applicable generation terms and any third-party inputs. Preserve author attribution where applicable.

### Static JavaScript libraries

- Chart.js 4.5.1 has a clear MIT notice in `static/pages/chart.js-LICENSE.md`; the root NOTICE also records the exact version and SHA-256 of the inlined asset. Retain the notice if this asset is used.
- Reveal.js 5.1.0 is identified in its bundled header as MIT. Retain the upstream notice and verify the shipped file matches the claimed version.
- vis-network 9.1.9 identifies dual Apache-2.0 OR MIT licensing in its header and contains core-js 3.33.0 provenance metadata. Preserve both applicable notices and verify the precise upstream package/build.
- Mermaid is still **unresolved**: the minified file's size prevented retrieval through the current text-only GitHub inspection, and no authoritative version/licence notice has yet been matched to the exact file. It must remain excluded from a distributable HLNA payload until its version, upstream source, licence, notices and digest are verified.
- Do not treat the repository's top-level Apache-2.0 licence or general NOTICE as a blanket licence for all bundled third-party media and fonts.

### Payload decision

The upstream manifest's broad `static/` inclusion is convenient but too coarse for HLNA's provenance gate. Build an explicit HLNA asset allowlist with one record per retained file (or a rigorously grouped set of identical provenance): path, SHA-256, byte size, source project and exact version/commit, licence, copyright/attribution, notice file, modification status, and distribution decision. CI should fail if a packaged file is absent from the register or if its digest changes without review.

**Decision:** reuse the manifest-driven staging mechanism, but replace the wholesale static-directory copy with a reviewed allowlist. Until the font and Buddy provenance gaps and Mermaid's licence are resolved, do not import these assets into HLNA's distributable payload. Replacing them with a smaller, properly documented HLNA-owned asset set is preferable to inheriting an unnecessary 3 MB font catalogue and 20 character packs.


## 13. Core chat dependency seam: findings from server, model and agent modules (30 November 2026)

A further pass over the pinned runtime shows both a useful seam and a significant extraction cost:

- `src/row_bot/server.py` is a very small ASGI host: it imports FastAPI, constructs one app with a lifespan, and exposes startup/shutdown registration. This is a clean reusable pattern for an HLNA-owned service shell.
- The actual executable entry point is not that small host. `row_bot.app` performs broad wiring and startup, and `row_bot.models` is a 155 KB provider/model catalogue module with extensive support for cloud providers, model discovery and authentication alongside Ollama.
- `row_bot.agent.py` is approximately 480 KB and directly imports LangChain message abstractions, LangGraph types, provider routing, thread/checkpoint storage, learning gates, tool registration and many other product subsystems. The tool registry is imported as a registration side effect.
- `row_bot.threads` and `row_bot.memory_extraction` tie conversation state, checkpointing, extraction and embedding/knowledge-graph behavior into the broader application. These are valuable capabilities but are not a drop-in minimal chat engine.
- The agent code's direct imports mean simply hiding UI features or not exposing a route will not reliably remove the associated dependency or authority. The import graph and registration model need explicit modular boundaries.

### What is reusable with comparatively low coupling

1. The FastAPI lifespan/startup/shutdown pattern from `server.py`.
2. The general provider adapter concept and Ollama transport implementation, after isolating HLNA's chosen provider contract and reviewing all dependencies.
3. Selected conversation/thread persistence and migration patterns, after defining HLNA-owned storage paths and data ownership.
4. Permission/approval concepts and the UI flows, only after the underlying action execution is moved behind an HLNA-owned broker.
5. Individual tools or frontend components that pass the asset, licence, permission and dependency gates.

### What should not be treated as a low-effort transplant

- `app.py` plus `agent.py` as a supposedly small "core" without the surrounding startup, provider, storage and tool systems.
- The complete `models.py` provider catalogue if HLNA's default is a local Ollama endpoint.
- The full tool package import side effects, or the full LangGraph runtime, until a capability-by-capability decision establishes they are worth their dependency and security footprint.
- The upstream data directory and settings conventions without an HLNA-owned migration and privacy boundary.

### Architecture implication

The best route is likely a **selective reuse of Row-Bot's proven product subsystems behind an HLNA-owned thin host**, not an unmodified application fork and not an immediate rewrite of every feature.

For the first usable slice, define a small HLNA service contract: health/readiness, provider configuration, streaming chat, conversation CRUD, cancellation, and explicit tool invocation through a deny-by-default permission broker. Implement the Ollama path first. Add durable chat storage and settings next. Then bring over selected mature Row-Bot modules one at a time, retaining their tests and provenance where possible. LangGraph or the upstream agent may still be adopted for advanced orchestration, but only after a clean core chat slice demonstrates that the extra graph/tool dependencies are justified.

This is a proposed proof-of-fit sequence, not a final foundation rejection. The adoption decision remains gated on a minimal runnable slice and the remaining asset/licence evidence.


## 14. Refined startup import and minimum-core dependency boundary (30 November 2026)

This section refines the earlier static dependency assessment from the exact pinned source. It distinguishes top-level imports from imports inside functions and avoids treating every declared extra as an eager runtime requirement.

### Actual startup path

The pinned `row_bot.app` imports the following substantial subsystems at module load:

- FastAPI/Starlette server shell and runtime path/data helpers.
- `row_bot.models` (which imports the Ollama Python client at module load, but most provider-specific SDK imports are deferred elsewhere).
- Memory extraction, dream cycle and task scheduler (`apscheduler`).
- Channel configuration/registry; individual Telegram/Slack/SMS/Discord/WhatsApp channel adapters are loaded dynamically.
- Voice session coordinator (this particular coordinator is lightweight: its module imports only Python standard-library modules).
- Access/mobile routes, integrations, client platform and browser-local voice services later in the module.

Startup then schedules `startup_imports.warm()`. Its fixed import order is:

1. `row_bot.knowledge_graph`: top-level imports include NetworkX and NumPy. FAISS imports occur inside specific vector-search functions rather than in the initial module header.
2. `row_bot.mcp_client.runtime`: top-level requirements include `langchain_core` and Pydantic. The MCP SDK itself is imported lazily by `_load_sdk()` when MCP is used; the SDK is not a necessary import merely to load this runtime module.
3. `row_bot.tools`: imports the tool registry and then imports 38 modules in `_CORE_TOOL_MODULES`; six more modules (chart, MCP, developer, designer, browser and computer-use) are attempted as optional imports outside test mode.

The 38-module "core" tool list is an upstream product grouping, not a minimal HLNA capability set. It includes shell, Gmail, Calendar, Outlook, X, media generation/editing, custom tool building, agent/goal orchestration, updater and other broad product capabilities. Many third-party SDK imports inside these modules are lazy, but the modules themselves import shared Row-Bot subsystems and LangChain/Pydantic abstractions. Therefore, the label "core" must not be interpreted as "small, safe, or required for local chat".

### Dependency declarations versus observed import needs

- The base `[project].dependencies` currently declare FastAPI/Starlette/Uvicorn, websockets, Ollama, the LangChain/LangGraph stack, numerous cloud-provider SDKs, several web-search clients, NetworkX, NumPy, APScheduler, desktop/tray libraries, document/image helpers and other facilities.
- The upstream verifier's `core` group repeats a similarly broad set and checks imports for multiple cloud providers and search integrations even when a user only wants a local Ollama endpoint.
- The optional extras do separate several genuinely heavy families (voice/audio, designer, browser, channels, MCP SDK/adapters, developer, local embeddings, media). However, that separation is incomplete: some related packages remain in base dependencies, and the default app startup still imports the knowledge graph, MCP runtime wrapper, task/memory subsystems and the 38-module tool registry.
- `row_bot.voice.coordinator` is not a major dependency-size culprit: it is standard-library-only. The voice *runtime/model* packages are separately declared in the voice extra.
- The MCP SDK is lazily imported, but the MCP runtime wrapper is still loaded by startup and relies on LangChain Core/Pydantic. A narrowed HLNA startup can omit the wrapper entirely until the MCP capability is installed/enabled.
- The knowledge graph's initial import needs NetworkX and NumPy; FAISS is imported in vector operations. This suggests a possible staged memory design: SQLite conversation/history core first, graph and semantic recall as a separately activated capability, rather than loading the full graph on every first launch.

### Recommended first-slice capability boundary

For the first usable Windows/Linux slice, the default install should contain only:

1. HLNA desktop shell, lifecycle supervision, authenticated local IPC and settings/data-path ownership.
2. One local provider adapter (Ollama/OpenAI-compatible HTTP), streaming chat, cancellation and health/readiness.
3. Conversation CRUD and durable SQLite history.
4. Permission broker and an auditable activity/approval journal, with no shell or arbitrary process execution exposed by default.
5. A very small read-only tool set only after each action is explicitly brokered (for example calculator and bounded system information; filesystem access should be a separate scoped permission).
6. Explicit provider configuration; no hosted-provider SDKs, channel integrations, browser, MCP, voice, embedding models or media stack in the default dependency profile unless a selected feature demonstrably requires them.

Keep the following out of the default startup/import graph: the 38-module upstream tool registry, graph/vector memory, background memory extraction/dream cycle, channels, browser/computer-use runtime, MCP, developer/designer/media, voice model services, updater telemetry/reporting paths and all remote integration SDKs. These are optional capability packs with their own dependency locks and permission declarations.

### Two viable reuse strategies — trade-off to validate

| Strategy | Reuse | Default dependency footprint | Main risk |
|---|---|---|---|
| **A. Reuse Row-Bot agent/runtime** | LangGraph agent, provider routing, checkpointing, selected tools and mature safety workflows | Still includes a substantial LangChain/LangGraph/provider/storage graph; must prune many imports and provider declarations | High coupling and difficult-to-prove minimal import boundary |
| **B. Thin HLNA core, selective Row-Bot modules** | FastAPI lifecycle pattern, Ollama adapter ideas, selected persistence/migration/tool implementations and UI components | Potentially much smaller: FastAPI/Starlette/Uvicorn, HTTP client or Ollama SDK, Pydantic only if useful, SQLite/stdlib, UI runtime | More HLNA integration/orchestration code; advanced agent features arrive later |

**Current recommendation:** validate Strategy B first for the first usable product slice, while preserving Strategy A as an optional advanced-agent integration if the measured benefit justifies its dependency and maintenance cost. This is not a commitment to reimplement the whole assistant: reuse individual mature modules where their import boundaries and licence/permission requirements are clean. A simple local chat baseline should be measured before selecting LangGraph as a mandatory default dependency.

### Evidence and limits

This is static source inspection at Row-Bot commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`. It is not a Python import trace, clean-environment dependency resolution, built-payload audit, runtime measurement or proof that Strategy B's exact dependency set will work. The next validation artifact should be a minimal import probe and clean locked environment for the proposed capability list, followed by one Windows chat/persistence smoke test. Do not remove packages from the upstream lock by hand or call a profile minimal until that probe passes.


## 15. Capability-to-module reuse map for the first HLNA slice (30 November 2026)

The following is a planning map from the pinned source, not an approval to import each module. "Defer" means do not load or distribute in the default profile; it does not mean discard the product capability permanently.

| HLNA capability | Pinned Row-Bot source candidates | First-slice decision | Dependency / coupling observation |
|---|---|---|---|
| Desktop shell and lifecycle | `server.py`, `app_port.py`, `application/lifecycle.py`, Tauri/client packaging patterns | Reuse lifecycle patterns and proven UI components selectively | Full `app.py` is a broad product composition root, not a thin server |
| Local model chat | `providers/ollama.py`, `models.py`, provider model/catalog types | Reuse protocol behavior and edge-case tests; extract a small adapter rather than transplanting the entire provider catalogue | Ollama adapter imports catalog/model types and later imports `models.py`; the latter is 155 KB and includes broad provider configuration |
| Streaming/cancellation | Agent stream/cancellation implementation and provider contracts | Keep cancellation as a first-class core contract; validate a small implementation before adopting full agent graph | Full stream path is coupled to LangGraph, checkpointing, prompt assembly and provider routing |
| Conversation history | `threads.py`, checkpoint reader, thread cleanup and data-path patterns | Reuse schema/migration ideas and tests; consider a simple SQLite history layer for the first slice | `threads.py` is 128 KB, imports LangGraph SqliteSaver at module load and pulls tasks, memory extraction, autonomy, designer and provider subsystems |
| Long-term memory / knowledge graph | `memory.py`, `knowledge_graph.py`, memory policy/evolution | Defer graph/vector memory; retain an interface so it can be added as an optional capability | Graph module imports NetworkX and NumPy; FAISS is deferred to vector operations; extraction also couples to threads/models/tools |
| Read-only calculator | `calculator_tool.py` | Candidate for early reuse after permission-broker adaptation | Imports LangChain Core/Pydantic; `simpleeval` is currently a base dependency |
| System information | `system_info_tool.py` | Candidate for early reuse with a strict read-only allowlist | Imports psutil and LangChain Core |
| Filesystem access | `filesystem_tool.py`, `url_reader_tool.py` | Defer until scoped path grants and read/write policy exist; start with no ambient filesystem access | Filesystem module has internal attachment/media/workspace coupling; URL reader includes SSRF/address-safety logic worth preserving if adopted |
| Shell / process execution | `shell_tool.py`, approval gate, process cancellation | Not in default first slice; later only through HLNA-owned broker | Powerful local authority; imports process/secret/policy machinery and requires robust broker enforcement |
| Web search and URL reading | `web_search_tool.py`, `duckduckgo_tool.py`, `url_reader_tool.py` | Optional network capability with explicit provider/network policy | Tavily/DDGS/search packages and outbound requests are not needed for offline local chat |
| Mail/calendar/social integrations | Gmail, Calendar, Outlook and X tools | Defer as separately enabled connectors | OAuth/account-token stores, Google APIs, Microsoft Graph and external service permissions |
| Browser/computer use | browser/computer-use tools and browser service | Defer; rebuild platform interaction behind the HLNA broker | Playwright/browser binaries and CUA Driver must not become default; remove PostHog-bearing CUA Driver path |
| Voice | `voice/coordinator.py`, browser voice service, TTS/STT modules | Defer model/audio runtimes; retain lightweight UI/state contract if useful | Coordinator is stdlib-only; voice extra includes heavyweight STT/TTS/ONNX/audio stacks |
| MCP | `mcp_client/runtime.py`, MCP tool | Defer until broker and plugin provenance rules are in place | Runtime wrapper imports LangChain Core/Pydantic; MCP SDK/adapters are optional and SDK load is lazy |
| Documents/media/design | document, chart, presentation, pages, media, video, image and sound tools | Defer to optional packs | Pandas, Plotly, Kaleido, OpenCV, AV, PDF/Office and model/provider dependencies |
| Tasks/scheduling | `tasks.py`, task tool | Add only after core chat is stable and task permissions/confirmation model is defined | APScheduler is base; tasks module is 214 KB and owns substantial persistence/scheduling behavior |
| Agents/delegation | `agent.py`, `agent_orchestrator.py`, agent tool | Advanced optional capability after baseline proof | Agent module ~480 KB; LangGraph and extensive prompt/provider/thread/tool coupling |
| Updates | `updater.py`, updater tool | HLNA-owned update mechanism; do not inherit upstream update endpoint/telemetry assumptions | Requires signed artifacts, rollback, trust policy and platform-specific installer integration |

### First-slice acceptance contract

A minimal implementation is not accepted merely because the app window opens. It must demonstrate, on a clean Windows environment:

- local Ollama connection and model selection without downloading a model automatically;
- streamed response with visible cancellation and bounded shutdown;
- conversation create/list/open/delete and persistence across restart;
- permission broker starts deny-by-default and rejects an ungranted action;
- one explicitly allowed read-only tool works, while a denied tool is blocked and journaled;
- no install-count or analytics calls, and no outbound request while idle beyond a user-selected local provider health check;
- no voice, browser, embedding, media or channel packages in the default locked environment unless the import probe proves a hard dependency.

The same service contracts should remain portable to CachyOS/Linux; OS-specific automation, screen capture and packaging belong behind platform adapters rather than the core chat process.

**Reuse principle:** prefer copying/adapting a well-tested, narrowly scoped implementation plus its tests over importing a large module with hidden global dependencies. If a candidate cannot be imported without initializing unrelated services, it is not a clean reusable unit yet; extract its interface or defer it.


### Additional provenance evidence — font acquisition and voice notices

A follow-up read of the pinned `scripts/download_designer_assets.py` establishes that the 25 font families were acquired from Google Fonts CSS2 endpoints, with WOFF2 URLs extracted from the returned CSS. The committed manifest stores only family/weight-to-filename mappings; it does not preserve the CSS response, original WOFF2 URL, download date, upstream revision, per-family licence text or copyright. Because the Google Fonts CSS response is not pinned to an immutable revision, the original acquisition cannot be reproduced exactly from the script and manifest alone. This confirms the provenance gap rather than closing it.

The font resolver also has an online Google Fonts CDN fallback when a font is not bundled or cached. For HLNA, do not carry that fallback into the default path: use a small documented set of system fonts or reviewed local fonts, and make any optional font download explicit and attributable. This avoids unexpected remote font requests and reduces the bundled asset surface.

The pinned root `NOTICE` provides useful specific voice-runtime disclosures:
- Pipecat 1.16 and its Silero VAD / Smart Turn model components, with their respective BSD-2-Clause/MIT terms;
- sherpa-onnx 2.0 and its bundled ONNX Runtime (Apache-2.0 / MIT);
- optional Moonshine Base (MIT) and Nemotron Speech Streaming 0.6B (NVIDIA Open Model License) model downloads;
- the bundled "Hey Row-Bot" ONNX wake-word model under Apache-2.0, with training-data provenance including LibriTTS-R and LibriSpeech (CC BY 4.0), Freesound CC0 clips and generated noise.
These disclosures should be preserved and expanded into an asset/model manifest if any voice component is adopted. The Nemotron Open Model License is not interchangeable with an OSI open-source software licence; its model-specific conditions need separate review.

Reveal.js acquisition is pinned in the asset downloader to jsDelivr `reveal.js@5.1.0`, which is materially better provenance evidence than the font flow; still preserve its MIT notice and verify the exact distributed file hash. The root NOTICE does not currently enumerate Reveal.js or vis-network even though their bundled headers identify licences. HLNA's generated third-party notices must be complete, not limited to whatever the upstream root NOTICE happened to list.


## 16. Bundled skills, tool guides and sound assets (30 November 2026)

The remaining non-code payload includes 18 bundled skills, 27 tool-guide directories and two WAV files (`sounds/timer.wav`, `sounds/workflow.wav`).

### Bundled skills and tool guides

- Sampled pinned bundled skill files (`brain_dump`, `humanizer`, `deep_research`, `claude_code_delegation`) identify `author: Row-Bot` in their frontmatter. They appear to be project-authored instruction content rather than third-party executable code. The root project Apache-2.0 licence is the starting licence evidence, subject to checking for any file-specific notices or copied material before redistribution.
- Their contents are tightly coupled to Row-Bot tool names, memory operations, UI concepts and approval workflows. They should be treated as **adaptation candidates**, not copied into HLNA unchanged. Remove Row-Bot-specific commands, replace them with HLNA capability names, and ensure skill text cannot grant permissions or imply that tools are available when they are not.
- Tool guides are also product instructions, not executable plugins. Their utility depends on the matching tools. Include only guides for capabilities actually shipped and enabled; do not bundle guides for unavailable shell, browser, voice, MCP, messaging or developer tools.
- Keep the original author/provenance and licence record when adapting any content. Review every retained skill for third-party quoted text, externally sourced recipes or unsafe assumptions rather than treating the `author` field as a complete provenance record.

### WAV sound effects

- The exact pinned payload contains `sounds/timer.wav` and `sounds/workflow.wav`.
- The source-tree inventory and file names do not establish who created or recorded them, whether they contain samples from another work, or what licence permits redistribution.
- Neither file has yet been matched to a clear source/creator/licence notice in the inspected root NOTICE or asset downloader.
- **Decision:** exclude both from HLNA's distributable payload unless their provenance and redistribution rights are established. Replacing them with original HLNA-created sounds is the lower-risk path.

### Resulting default payload policy

For the first HLNA release, do not inherit all 18 skills, all 27 guide directories, either WAV file, the full font catalogue or the Buddy packs wholesale. Start with HLNA-authored identity/help/permission guidance and a small number of adapted workflows tied to capabilities that are actually present. Treat every text asset as product content that needs provenance, relevance and safety review, even when it has no runtime dependency.


## 17. Frontend reuse boundary and API contract coupling (30 November 2026)

A focused inspection of the pinned React client confirms that the frontend is not a self-contained chat UI that can simply be placed over a new HLNA backend.

### Frontend facts

- The production frontend is React 19 + TypeScript + Vite. Its direct production dependencies include Radix UI primitives, xterm, graphology/Sigma, KaTeX, Lucide, resizable panels, React Router and Shiki, plus Geist/Geist Mono font packages.
- The app entry `frontend/src/main.tsx` wires far more than chat: Buddy sessions/following/voice, knowledge sessions, proactive state, native lease/access renewal, PWA status, workspace/panels, page lifecycle and the shared API controller.
- The API boundary is substantial: `frontend/src/api/controller.ts` is about 230 KB, `http.ts` about 100 KB, and `types.ts` about 70 KB. The controller and transport depend on the generated `contracts/client-platform/v1/typescript/client` wire contract.
- The workspace shell imports many product panel types and state machines (browser, pages, video, workflows, agents, knowledge, workspace processes, etc.). The UI is deliberately modular internally, but its runtime contract is broad and Row-Bot-specific.

### Reuse decision

- **Good reuse candidates:** selected design-system primitives, accessibility patterns, responsive panel/layout mechanics, interaction patterns, and isolated components that do not require Row-Bot API state.
- **Not a drop-in candidate:** `main.tsx` + Workspace + the complete API controller/HTTP transport without also adopting or reimplementing a large part of the Row-Bot client-platform protocol and its corresponding server routes.
- **Recommended HLNA approach:** keep the visual/interaction ideas and selectively transplant isolated components after extracting HLNA-owned types and service contracts. Build the first HLNA conversation UI against a small explicit API contract (health, provider config, conversation list/create/open/delete, stream/cancel, tool approval/activity). Do not port the 230 KB controller or generated protocol wholesale for a first chat slice.
- The font packages Geist and Geist Mono are declared production dependencies (OFL-1.1 per the earlier lockfile scan). If retained, preserve their exact package licence and copyright files and verify the actual built font files. The frontend font packages are distinct from the older 25-family static Designer font bundle.

### Architecture consequence

The thin-core recommendation now applies to both sides of the app: an HLNA-owned backend contract and an HLNA-owned small UI surface. Reusing the whole Row-Bot React client would pull in much of the same feature surface and API assumptions that the minimal backend is intended to avoid. This does not rule out adopting the full client later if HLNA deliberately adopts a sufficiently broad set of its backend contracts and the additional payload remains justified.


## 18. Import-boundary matrix and HLNA extraction decisions (30 November 2026)

This matrix consolidates the static source review into an implementation boundary. It is deliberately a **candidate map**, not proof that a module can be imported independently: the pinned submodule is a gitlink in this repository, so the detailed import graph must be generated against the checked-out submodule during the next local audit pass.

| Capability / upstream area | Observed boundary and coupling | HLNA decision | Required extraction / proof |
|---|---|---|---|
| Desktop lifecycle and API host | `row_bot.app` is a composition root that imports provider/model, memory, dream-cycle, scheduler, channel, voice, access and integration systems | Do not use as the first HLNA composition root | Create an HLNA-owned lifecycle host; add services only through explicit registration; prove startup imports no optional capability |
| Local Ollama chat | `providers/ollama.py` depends on the provider catalogue/model types and later reaches the broad models module | Reuse protocol ideas and targeted code only; not a drop-in adapter | Define a small provider interface and Ollama-compatible HTTP streaming adapter; test streaming, cancellation, timeouts and bounded shutdown without importing the broad model registry |
| Model/provider catalogue | `models.py` is part of the wider provider and application model graph | Defer wholesale adoption | Extract only stable provider/model metadata contracts if they can be separated from hosted SDKs and application services |
| Conversation threads/checkpoints | `threads.py` imports LangGraph SqliteSaver and reaches tasks, memory extraction, autonomy, designer and provider systems | Do not make LangGraph a default dependency | Use a small SQLite conversation/event schema for first slice; evaluate LangGraph later as an optional advanced-agent profile |
| Agent runtime | `agent.py` is approximately 480 KB and has extensive prompt/provider/thread/tool coupling | Optional advanced profile; not part of minimum core | Extract behind a versioned agent service boundary; measure package/import/runtime cost and ensure broker checks every tool call |
| Tool registry | `tools.__init__` registers 38 modules as upstream “core”; the list includes shell, communications, media, builders, orchestration and updater | Reject upstream core list as HLNA core | Start with a deliberately tiny allowlist; each tool declares capability, input/output schema, risk, required grants and audit events; dynamic optional packs register through broker |
| Knowledge graph | Startup warm-up imports knowledge graph; graph module imports NetworkX and NumPy; FAISS is deferred to vector functions | Defer graph and vector memory from baseline | Start with SQLite conversation persistence; later evaluate graph memory as an optional pack with measured cost and explicit retention controls |
| MCP runtime | Wrapper imports LangChain Core/Pydantic; MCP SDK itself is lazy-loaded | Defer until permission broker and tool provenance are stable | Build an HLNA MCP adapter that treats each server/tool as untrusted and routes every invocation through the broker; no ambient filesystem/shell grants |
| Voice | Session coordinator is standard-library-only; speech runtime/model stack lives in optional voice extra | Keep voice out of default package; reuse lightweight session concepts only | Separate UI/session contracts from model runtimes; model/licence manifest and explicit download/enable flow required |
| Tasks and scheduling | APScheduler is in base; `tasks.py` is approximately 214 KB and owns persistence/scheduling behavior | Defer autonomous schedules until permissions, approvals and journaling are implemented | Add bounded user-created tasks later; every scheduled action re-enters the same broker and expires/revalidates grants |
| Browser/computer use | Browser stack and CUA Driver are separate; CUA Driver manifest includes PostHog endpoint and disclosure flow | Do not ship upstream CUA Driver; preserve capability goal via HLNA adapters | Windows UI Automation and Linux portal/Wayland adapters behind broker; screen observation separate from control and off by default |
| React UI/API | React entry, workspace shell and large API controller are bound to Row-Bot client-platform contracts | Reuse isolated components/patterns, not full shell for first slice | Implement a compact HLNA API contract for health, provider config, conversations, streaming/cancel, approval and activity |
| Installer/runtime | Upstream Windows installer installs locked all-extras Python environment | Reuse deterministic staging, embedded runtime and per-user install mechanics; reject all-extras default | Separate locked resolutions for core and optional feature profiles; prove the core lock from a clean environment, not manual package deletion |

### First-slice dependency boundary

The initial service graph should contain only: desktop host/lifecycle, authenticated local IPC, provider interface plus Ollama-compatible transport, SQLite conversation storage, permission broker/policy store/journal, and a small read-only tool registry. React UI should depend only on the compact HLNA API. No scheduler, channel registry, broad model catalogue, hosted-provider SDK set, vector database, graph store, browser runtime, voice model stack, media stack, learning engine, install counter or third-party CUA runtime should be imported at startup.

### Import-graph verification to run before source adoption

Against the pinned submodule checkout, generate a machine-readable direct-import graph and a transitive closure for these roots: `row_bot.app`, `row_bot.providers.ollama`, `row_bot.models`, `row_bot.threads`, `row_bot.agent`, `row_bot.tools`, `row_bot.knowledge_graph`, `row_bot.mcp_client.runtime`, and `row_bot.voice.coordinator`. Record internal modules and external distributions separately; mark conditional imports and function-local imports distinctly. Then run isolated import probes in a clean environment for the exact candidates. The result should identify the smallest extractable files, not just package-level dependencies. Do not infer a clean boundary from a successful import in the full upstream environment.

### Payload manifest implementation contract

Before adopting any upstream assets, add a deterministic staged-payload manifest generator with these fields per file: normalized relative path, byte size, SHA-256, payload profile, source project, immutable source commit or exact package version, source URL where available, licence identifier, notice path, modification status, and distribution decision (`include`, `exclude`, or `review`). The generator must fail release validation when a staged file has no provenance record or remains `review`; it must not infer legal permission from file extension, folder name or a package's root licence. Keep a separate asset/model record for downloaded weights and runtime-fetched assets, including terms and explicit user action. The first implementation should report only and validate a hand-reviewed allowlist; automatic licence guessing is explicitly out of scope.

### Status and limits

This section is based on the static findings already recorded in sections 11–17. No import graph, clean-environment probe, staged installer manifest, source build or runtime test has been run. The table is a concrete implementation plan, not a claim that upstream modules are already extracted or HLNA is buildable.


## 19. Reproducible audit tooling — 3 December 2026

Two small standard-library Python utilities have been added to convert the static audit plan into repeatable local evidence.

### Static import graph generator

`scripts/analyze_python_import_graph.py` indexes Python modules beneath `upstream/row-bot/src` and parses source with `ast`. It does not import or execute upstream modules. It records source/target names, source line, lexical scope, conditional/try context, internal module resolution, external top-level imports, and root-specific transitive internal closures. The nine roots are the ones named in section 18.

Run from the repository root:

```powershell
py -3.13 .\scripts\analyze_python_import_graph.py
```

Outputs:
- `artifacts/import-graph/row-bot-import-graph.json`
- `artifacts/import-graph/row-bot-import-graph.md`

The installed distribution mapping reflects the interpreter environment running the script. Run in the intended clean audit environment and reconcile it with the pinned dependency locks. AST resolution is conservative: dynamic imports, namespace-package behavior, attribute-vs-module ambiguity in `from ... import ...`, and runtime branch conditions require manual review. This report is not a clean import probe or runtime trace.

### Staged-payload provenance manifest

`scripts/build_payload_manifest.py` hashes regular files in an explicitly supplied staging directory and maps them to a reviewed JSON allowlist. It records normalized path, byte size, SHA-256, payload profile, source project, immutable source revision/version, source URL where available, licence identifier, notice path, modification status, and distribution decision. It also reports unmapped files, stale allowlist paths, invalid metadata, and staged symlinks requiring manual review.

A blank template is provided at `packaging/payload-allowlist.example.json`. Copy it to a local working file, add only evidence-backed entries, and run report-only against the actual stage directory. Do not run against the repository root. The optional `--enforce` mode blocks unmapped files, review decisions, invalid/missing required metadata, stale allowlist paths, and symlinks.

### Current evidence status

The scripts and documentation are committed, but neither utility has yet been executed against the user's local clone or the staged installer payload. Their outputs, parse-error counts, and Windows behavior remain unverified. Do not claim that import isolation, a minimal dependency set, payload completeness, or packaging readiness has been established until the generated reports are reviewed and isolated import probes are run.
