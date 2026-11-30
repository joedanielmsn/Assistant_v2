# Row-Bot v5.4.0 — Controlled Source Adoption Runbook

**Target repository:** `joedanielmsn/Assistant_v2`  
**Pinned upstream:** `https://github.com/siddsachar/row-bot`  
**Pinned commit:** `29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Status:** Procedure prepared; do not execute until licence, payload, privacy and proof-of-fit gates are cleared.

## 1. Adoption principles

- Keep Assistant_v2 as the single HLNA repository.
- Keep the upstream audit submodule at `upstream/row-bot` pinned to the exact commit for comparison and provenance.
- Import the approved source snapshot as a Git subtree under a clearly named foundation path (proposed: `src/foundation/row-bot` or `src/row-bot`; choose one canonical path before import).
- Do not maintain a second full clone as the production source.
- Preserve upstream history when practical. The import must be reproducible and attributable to the exact upstream repository and commit.
- Keep HLNA branding, user data, privacy, permission broker, adapters, installer identity and platform-specific policy outside opaque upstream changes where possible.
- Every upstream modification must be recorded with path, reason, date, test evidence and upstream status.

## 2. Preconditions — all mandatory

1. Confirm the audit submodule's HEAD equals `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.
2. Confirm the source tree and release files (`LICENSE`, `NOTICE`, package locks, installer scripts, manifests) are from that exact snapshot.
3. Complete the Python, frontend, native library, model, font, sound, icon, skill and installer payload licence inventory.
4. Decide the desktop dependency profile; do not import an all-extras payload as the default merely because upstream exports one.
5. Close or explicitly isolate GPL/LGPL/MPL/custom terms, including WhatsApp bridge, FFmpeg, num2words, fonts/models and downloaded assets.
6. Prepare and review the no-telemetry patch plan; install-count and CUA telemetry paths must be removed, not merely hidden by environment variables.
7. Approve the CUA replacement design and prove the permission broker is the only route to OS control.
8. Complete the smallest Windows proof-of-fit: clean build, launch, local model connection, one chat, persistence/reopen, one harmless read-only tool, exact approval/denial/cancel, and network observation showing no product telemetry.
9. Capture an initial process/idle resource baseline. Do not claim runtime performance from source inspection.
10. Record a go/no-go review in the roadmap and source reuse register.

If any mandatory item is unresolved, keep the subtree import deferred.

## 3. One-time Git subtree import

Perform from a clean working tree in a local clone. First create a dedicated import branch from the approved development branch. Verify the submodule and source identities:

```powershell
git status --short
git submodule status upstream/row-bot
git -C upstream/row-bot rev-parse HEAD
git -C upstream/row-bot show -s --format="%H %s"
```

Expected upstream HEAD: `29f38e47f76e41ba86e866b5d91454f4fd4899c1`.

Add the canonical upstream remote (if absent), fetch, and verify that the commit is reachable:

```powershell
git remote add row-bot-upstream https://github.com/siddsachar/row-bot.git
git fetch row-bot-upstream --tags
git cat-file -e 29f38e47f76e41ba86e866b5d91454f4fd4899c1^{commit}
git show 29f38e47f76e41ba86e866b5d91454f4fd4899c1:LICENSE
git show 29f38e47f76e41ba86e866b5d91454f4fd4899c1:NOTICE
```

Use the actual verified upstream ref/commit with Git subtree. A tag name is only a human label; the commit SHA is the identity:

```powershell
git subtree add --prefix=src/foundation/row-bot row-bot-upstream 29f38e47f76e41ba86e866b5d91454f4fd4899c1
```

Do not use `--squash` for the first import if preserving upstream history is practical and repository size remains acceptable. If a squashed import is chosen for maintainability, record that choice and retain the full upstream commit mapping in the provenance manifest. Never delete the audit submodule as part of the initial import.

After import, verify:
- `git log --follow -- src/foundation/row-bot` and upstream ancestry/provenance.
- Imported LICENSE/NOTICE match the pinned upstream snapshot.
- The imported tree matches the pinned source before HLNA patches (compare a generated tree/file manifest).
- No unrelated source, generated secrets, user data or build outputs were imported.
- `git status` is clean before applying HLNA patches.

## 4. Provenance and notice files

Create and maintain:

- `THIRD_PARTY_NOTICES/row-bot/LICENSE` — exact upstream licence.
- `THIRD_PARTY_NOTICES/row-bot/NOTICE` — exact upstream notice.
- `THIRD_PARTY_NOTICES/README.md` — index of third-party components and where notices ship.
- `docs/governance/UPSTREAM_PROVENANCE.md` — upstream URL, release, immutable commit, tag verification, import date, subtree prefix, import command, history strategy and local patch policy.
- `docs/governance/SOURCE_REUSE_REGISTER.md` — exact imported paths, retained modules, removed modules, replacements, modifications and per-component licence status.
- A machine-readable `third_party/provenance.json` or equivalent — source, commit, licence, notices, patch set, build profile and asset inventory.
- A generated SBOM for each release (CycloneDX or SPDX) from the final installed payload, not merely from the full development checkout.

Keep licence texts adjacent to the corresponding component where required. Do not assume a root-level Apache-2.0 file supersedes upstream notices or copyleft obligations.

## 5. HLNA patch layers

Keep changes in reviewable, logically grouped commits:

1. **Identity and paths:** product name, app IDs, data root, executable, window/tray branding and update identity.
2. **Privacy:** remove install-count sender, API/schema/UI/client-contract/tests and collector service; remove CUA PostHog endpoint, telemetry manifest, disclosure and runtime download/client; audit all other network destinations.
3. **Security:** default-deny broker, authenticated IPC, exact-action consent, capability expiry, target scoping, audit journal, secret isolation, safe cancellation and fail-closed behavior. Ordinary upstream shell/MCP subprocesses run with host privileges; sandbox availability must never be mistaken for broker enforcement.
4. **Computer use:** replace upstream CUA driver with typed HLNA Windows UI Automation and consented Windows Graphics Capture adapters. User must see target, action and scope; capture/control grants are separate, visible, revocable and off by default.
5. **Lifecycle/resource:** lazy-load channels, schedulers, voice, browser, learning and optional providers; implement Low Power/Balanced/Full profiles with no hidden background work.
6. **Packaging:** select explicit dependency extras, exclude separate services/bridge, generate notices/SBOM, verify WebView2, preserve per-user data and support offline install.
7. **Brand and UX:** HLNA identity, calm interface, setup, permission center, privacy settings and recovery flows.

Each patch group must have a source-path list and minimal focused checks. Avoid unrelated formatting or broad refactors that make future upstream merges harder.

## 6. Upstream update procedure

Do not pull upstream changes directly into the production subtree without review.

For each upstream release:
1. Fetch the upstream remote and record new tag, commit, signature status and release assets.
2. Compare new commit against the currently adopted upstream base.
3. Review security advisories, changelog, dependency locks, installer payload, licence/NOTICE changes, telemetry, CUA and permission-related changes.
4. Update the audit submodule to the candidate commit on a dedicated audit branch.
5. Re-run the dependency/asset/SBOM checks and targeted upstream tests.
6. Review conflicts with HLNA patch groups and identify changed/removed upstream APIs.
7. Run the focused Windows smoke and security tests.
8. Merge the upstream subtree update only after approval; preserve the upstream merge ancestry and record the exact commit.
9. Reapply/reconcile HLNA patches in small commits; never overwrite HLNA privacy/security changes to resolve a conflict.
10. Update provenance, notices, source reuse register, lockfiles and roadmap.

Recommended update command after initial adoption (run only on a dedicated branch after review):

```powershell
git fetch row-bot-upstream --tags
git subtree pull --prefix=src/foundation/row-bot row-bot-upstream <reviewed-upstream-commit>
```

The placeholder must be replaced with the reviewed immutable commit SHA. Do not automate blind subtree pulls.

## 7. Rollback and fallback

Keep the previous known-good HLNA commit and the LaRuche fallback research intact. If an upstream update or patch breaks the build, revert the discrete update/patch commit rather than rewriting the imported history. If Row-Bot fails a mandatory gate, stop further integration and document the blocker; evaluate LaRuche v1.7.0 against the same privacy, licensing, Windows packaging and permission criteria before switching.

## 8. Current status

No subtree import has been executed. The current audit-only submodule remains the source-of-truth snapshot. The adoption gate is blocked by incomplete dependency/asset licensing, pending telemetry/CUA replacement, and the absence of an executed Windows proof-of-fit. This is intentional; the source should not be imported before those risks are understood.
