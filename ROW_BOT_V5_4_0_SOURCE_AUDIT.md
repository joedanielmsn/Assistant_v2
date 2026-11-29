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
