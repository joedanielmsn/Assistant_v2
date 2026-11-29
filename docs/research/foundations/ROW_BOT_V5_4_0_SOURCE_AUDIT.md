# Row-Bot v5.4.0 — Pinned Source and Licensing Audit

**Review date:** 30 November 2026  
**Status:** Exact release identity and top-level licence/NOTICE verified; full dependency and distribution audit remains in progress. Current build/proof-of-fit platform: Windows only; Linux validation is deferred until the user has access to a Linux machine.  
**No upstream application source has been imported into HLNA.**

## 1. Exact source identity

- Canonical repository: https://github.com/siddsachar/row-bot
- Release: [v5.4.0](https://github.com/siddsachar/row-bot/releases/tag/v5.4.0)
- Release commit: `29f38e47f76e41ba86e866b5d91454f4fd4899c1`
- Commit date: 29 November 2026
- Commit message: `5.4 final pass: fixes from the real-user test on Windows and Mac`
- Commit signature: GitHub reports the commit signature as verified.
- Release tag metadata: the GitHub release currently reports `immutable: false`; the tag itself is not the verified object. Pin the immutable commit above, not a moving branch or tag name.
- Recursive source tree at that commit: 5,672 entries.

The exact v5.4.0 snapshot was queried for its `LICENSE` and `NOTICE`; both were retrieved successfully. The release's `LICENSE` identifies Row-Bot Contributors, Copyright 2026, and Apache License 2.0. The matching `NOTICE` lists additional third-party components and their terms.

## 2. Top-level licence

**Row-Bot application:** Apache-2.0 at the pinned v5.4.0 release.

- [Pinned LICENSE](https://github.com/siddsachar/row-bot/blob/v5.4.0/LICENSE)
- [Pinned NOTICE](https://github.com/siddsachar/row-bot/blob/v5.4.0/NOTICE)
- [Pinned commit](https://github.com/siddsachar/row-bot/commit/29f38e47f76e41ba86e866b5d91454f4fd4899c1)

HLNA's own project licence is also Apache-2.0. This is compatible at the top-level, but it does not relicense Row-Bot's dependencies, assets, models or optional downloads.

## 3. Third-party items declared in the pinned NOTICE

The v5.4.0 NOTICE declares the following examples. This is an inventory of upstream declarations, not a substitute for checking each component's exact licence text and distribution obligations.

| Component / asset | Declared terms | HLNA handling |
|---|---|---|
| Public Suffix List | MPL-2.0 | Preserve source attribution and applicable MPL notices |
| Optional FFmpeg download | GPL-3.0-or-later on Windows/Linux; GPL-2.0-or-later on macOS Apple silicon | Do not bundle or auto-download by default; review separately if ever enabled |
| Chart.js 4.5.1 | MIT | Preserve its separate licence notice |
| Pipecat 1.16 voice extra | BSD-2-Clause | Preserve notice |
| Silero VAD weights | MIT | Preserve notice |
| Smart Turn v3.2 weights | BSD-2-Clause | Preserve notice |
| Pipecat resampler | BSD-2-Clause | Preserve notice |
| loudness, sentencex, loguru | MIT | Preserve notices |
| aiofiles | Apache-2.0 | Preserve notices |
| Markdown | BSD-3-Clause | Preserve notice |
| num2words | LGPL-2.1 | Keep as a separate package; review LGPL redistribution requirements |
| docopt | MIT | Preserve notice if distributed |
| sherpa-onnx 2.0 | Apache-2.0 | Preserve notices |
| ONNX Runtime | MIT | Preserve notice |
| Moonshine Base model | MIT | Verify model files and their own terms |
| Nemotron Speech Streaming 0.6B | NVIDIA Open Model License | Review model-specific terms before download or redistribution |
| Hey Row-Bot wake-word model | Apache-2.0 | Preserve model attribution |
| LiveKit wake-word encoder/training code | Apache-2.0 | Preserve attribution |
| Kokoro v1.0 | Apache-2.0 | Preserve attribution |
| Piper sample generator | MIT | Preserve attribution |
| LibriTTS-R and LibriSpeech training data | CC BY 4.0 | Preserve required attribution |
| Freesound clips in MS-SNSD | CC0 | Record provenance |

### Additional CUA Driver licence and telemetry

The pinned source includes `src/row_bot/computer_use/cua_runtime_manifest.json`, which identifies CUA Driver RS v0.20.0, its upstream commit, and an MIT licence. The same manifest explicitly records a PostHog telemetry endpoint and permitted event categories.

Row-Bot's `computer_use/client.py` describes the integration as opt-in and restricts the exposed tools. However, its child-environment builder sets the CUA update-check flag to off while removing inherited CUA telemetry environment variables. This does not meet HLNA's stricter no-telemetry requirement. **Do not ship this CUA Driver integration unchanged.** Replace it with HLNA-owned platform adapters as already specified in the blueprint.

### Install-count reporting

The pinned `src/row_bot/install_count.py` says install statistics are on by default when the collector URL is configured. It sends a pseudonymous installation identifier, app version and operating system at first use and at most daily. The source offers `ROW_BOT_INSTALL_COUNT=0` as an opt-out.

Even though the payload is described as excluding prompts, files, tools and models, HLNA's policy is no product telemetry. Set the opt-out as a packaging safeguard, then remove or hard-disable the feature in HLNA source and tests so it cannot be re-enabled accidentally.

### ONNX Runtime telemetry

The pinned source includes `src/row_bot/onnxruntime_telemetry.py`, which calls ONNX Runtime's telemetry-disable function before creating sessions. Preserve and verify this protection if the voice stack is retained.

## 4. Dependency and packaging observations

- `pyproject.toml` requires Python `>=3.12,<3.14`.
- `frontend/package.json` requires Node `>=24.15.0 <25` and npm `>=11 <12`.
- `installer/build_installer.ps1` checks for Node `v24.15.0` exactly. Its source-build path also requires Visual Studio Build Tools with the C++ x64 workload, Inno Setup, and Python 3.13.2 by default. These are developer/build-machine requirements; the published end-user installer bundles its Python runtime and does not require Node.
- Optional groups include voice, designer, browser, channels, MCP, local embeddings, media and a combined all-features group.
- `requirements.txt` is generated from `uv.lock` using `uv export --locked --all-extras`; it therefore represents the all-extras locked environment, not a minimal runtime profile.
- The release workflow pins Python 3.13.2 for Windows and 3.12.13 for Unix builds.
- Published v5.4.0 assets observed:
  - Windows x64 installer: 433,819,528 bytes; SHA-256 `91593ddebc05fd40791bb8f93422b3aa567a2384cb1c68cb62baef08e46213c6`.
  - Linux x86_64 tarball: 819,087,223 bytes; SHA-256 `6795aee569524933aa1db4840b22a112075e623f051bb8ae5d6d29d13d27337e`.
  - macOS arm64 DMG: 651,444,709 bytes; SHA-256 `ffc17d123722112298c9907f9200cbd94fd4ec2552190864c1f8a09a70cd94a6`.

Installer size is not a reason to reject Row-Bot for HLNA, but the all-extras dependency export makes a deliberate optional-feature and installed-runtime review important. Runtime performance and idle process behavior still need measurement.

## 5. Adoption gates

Before copying or vendoring source:

1. Review all direct and transitive dependency licences from the pinned `uv.lock`, plus frontend `package-lock.json` and nested package locks.
2. Map all bundled assets, fonts, icons, skills, model weights, generated files and installer payloads to their licences.
3. Inspect the exact release build payload to determine which optional extras are actually bundled.
4. Remove install-count reporting and the CUA Driver telemetry path.
5. Preserve the pinned Row-Bot `LICENSE` and `NOTICE` and all applicable third-party notices.
6. Record the precise paths reused and every local modification in `SOURCE_REUSE_REGISTER.md`.
7. Continue the focused Windows proof-of-fit as the only currently executable platform validation. Retain CachyOS/KDE Wayland as a required future platform validation when the user has Linux access.

No source import or release packaging is approved until these gates are addressed. This is an engineering audit, not legal advice.


## 6. Lockfile-level licence scan (30 November 2026)

The release's lockfiles were inspected directly. Lockfile declarations are useful evidence but do not replace checking the actual licence text and distribution contents.

### Frontend

- `frontend/package-lock.json` is lockfile version 3 and contains 415 package records including the root project (414 dependency records).
- Every dependency record declares a licence in the lockfile. The root project itself has no package licence field, as expected for a private build package.
- Declared licence counts across dependency records: MIT 356; Apache-2.0 20; ISC 14; BSD-2-Clause 8; BSD-3-Clause 3; BlueOak-1.0.0 4; MIT-0 2; MPL-2.0 2; OFL-1.1 2; CC-BY-4.0 1; CC0-1.0 1; 0BSD 1.
- The two MPL-2.0 packages are `@axe-core/playwright` and `axe-core` (test/accessibility tooling). The CC-BY-4.0 package is `caniuse-lite`. The two OFL-1.1 packages are the Geist font packages. Keep all applicable licence and attribution texts in the frontend third-party notices.

### Separate nested Node projects

The repository also has nested package locks which are not automatically part of the main frontend bundle:

- `services/install-count/package-lock.json`: 159 dependency records, including LGPL-3.0-or-later and MPL-2.0 packages. This service is tied to install-count reporting, which HLNA intends to remove entirely.
- `services/railway-relay/package-lock.json`: the same 159 dependency records and licence mix. Treat this as a separately deployed service, not as part of the local-first desktop payload unless the payload manifest proves otherwise.
- `src/row_bot/channels/whatsapp_bridge/package-lock.json`: 117 dependency records, including `libsignal` 6.0.0 under GPL-3.0 and Sharp/libvips components under LGPL-3.0-or-later. Do not silently bundle this optional WhatsApp bridge into an Apache-only distribution. If retained, isolate and distribute it as a separately identified optional component with its own licence and full compliance review, or replace/remove it.

### Python lockfile

- `uv.lock` contains 306 pinned Python package records, including versions and artifact hashes.
- The uv lock format does not include each package's licence expression or full licence text. Therefore, the Python dependency licence audit is **not complete** merely because the lockfile is present.
- Before the first redistributable HLNA build, generate a licence inventory from the exact installed Windows environment, reconcile every package against its pinned PyPI release metadata and source licence, inspect any vendored/native libraries, and preserve the relevant licence texts and notices. Flag missing, ambiguous, custom, GPL-family, LGPL-family, MPL-family, and model-specific terms for manual review.
- The lockfile covers all extras. The release export command uses `uv export --locked --all-extras`; this is broader than a minimal runtime install. Keep optional modules lazy at runtime, and decide explicitly which optional components are bundled versus fetched as separately licensed feature packs. No component may silently download a model or third-party runtime.

## 7. Windows build implications

- The main frontend lockfile is pinned and declares Node/npm version constraints; see [WINDOWS_DEVELOPMENT_SETUP.md](WINDOWS_DEVELOPMENT_SETUP.md).
- The source installer builder compiles native launcher binaries with MSVC and packages them with Inno Setup. The published installer is self-contained for end users, but reproducing it from source requires the separate developer toolchain.
- The current development environment is Windows-only. Linux packaging remains planned but cannot be validated until Linux access returns.


## 8. Concrete no-telemetry patch surface

The exact v5.4.0 source shows that setting `ROW_BOT_INSTALL_COUNT=0` is a useful temporary safeguard, but not a sufficient final implementation. The feature is started by `src/row_bot/app.py` and is exposed through the UI and client protocol.

The first HLNA patch should remove or replace the following surfaces together:

- Runtime scheduler and sender: `src/row_bot/install_count.py`.
- Startup and shutdown hooks: `src/row_bot/app.py` (starts and stops the install-count module).
- Frontend settings UI and tests: `frontend/src/features/settings/InstallCount.tsx` and its test.
- Client API surface: `frontend/src/api/types.ts`.
- Generated client-platform contract routes and wire types: `scripts/generate_client_platform_contracts.py`, corresponding schema files under `contracts/client-platform/v1/schema/`, and generated frontend contract output.
- API schema types: `src/row_bot/api/v1/schemas.py`.
- Profile backup/restore exclusions: `src/row_bot/profile_restore.py`.
- Backend/API tests: `tests/subsystem/client_host/test_install_count.py` and the install-count protocol tests.
- The separate collector project: `services/install-count/` and its CI/deployment workflow references.

Do not remove unrelated uses of the generic word `install_count` that describe marketplace download/popularity metadata. Remove only the install-stat reporting feature and its UI/API surface. Preserve unrelated feature behaviour.

For the CUA replacement, remove the upstream driver runtime download/manifest, disclosure flow, PostHog telemetry path and native CUA client integration. Do not remove the entire concept of computer use: implement the HLNA-owned Windows adapter behind the common permission broker and explicit user-selected capture/control grants.

## 9. Other telemetry checks

The pinned source contains additional privacy controls worth preserving and testing:

- `src/row_bot/onnxruntime_telemetry.py` calls ONNX Runtime's telemetry-disable API before a voice pipeline opens an ONNX Runtime session. This is especially relevant on Windows and must remain early in process startup.
- The voice-engine review says Pipecat core makes no network calls and its tracing/Sentry SDKs are not installed by default.
- The frontend README records that Vitest OpenTelemetry instrumentation is disabled and no telemetry packages/exporter are installed.
- The optional Learning training engine is a separate environment, not included in the main `all` extra, `requirements.txt`, or standard installers. Its entry point switches off Hugging Face/Unsloth/TRL reporting and installs a network guard. Keep it optional; do not introduce it into the default Windows install.

These are upstream-reviewed controls, not proof that every optional integration or downloaded third-party tool is telemetry-free. HLNA must maintain an allowlist of permitted external network destinations and verify that no new telemetry SDKs or background uploaders enter the build.

## 10. Optional WhatsApp bridge and GPL dependency

The Python WhatsApp adapter is included in the application source payload. Its bridge uses a separately provisioned Node runtime (`v22.15.0`) and installs its npm dependencies when the user activates the channel; it is not the frontend's Node v24.15.0 build runtime.

The nested `src/row_bot/channels/whatsapp_bridge/package-lock.json` includes `libsignal` 6.0.0 under GPL-3.0 and Sharp/libvips components under LGPL-3.0-or-later. The bridge is optional and should remain disabled until the user enables it. Before HLNA ships or provisions it, determine whether the dependency is downloaded directly from its upstream registry or bundled, provide the required licence/notice information, and assess whether a separate process/package boundary and distribution approach is appropriate. Do not silently place GPL-licensed code into the main Apache-2.0 application bundle.
