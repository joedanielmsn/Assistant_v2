# Next work session — HLNA

**Working branch:** integration/row-bot-v5.4.0  
**Environment:** Windows only. The previous CachyOS machine is unavailable.  
**Current foundation direction:** Row-Bot v5.4.0, pinned for audit only; no upstream application source has been imported.

## Session objective

Finish repository organization and close the remaining pre-import audit gaps, then make a clear go/no-go decision for converting the pinned upstream source into an in-repository Git subtree. Do not start broad feature implementation until provenance, licensing, payload and Windows baseline gates are understood.

## Planned sequence

1. **Confirm repository organization**
   - Check that the folder layout and moved documents are correct.
   - Review README links and remove stale root-level paths.
   - Keep the root uncluttered; create empty implementation directories only when the first real files are ready.

2. **Validate audit tooling**
   - Static-review scripts/windows-preflight.ps1 and scripts/audit_dependency_licenses.py.
   - Run what can be run in the available Windows environment once its prerequisites are present.
   - Record executed checks separately from static inspection; never label an unrun script or build as tested.

3. **Close upstream payload and licensing questions**
   - Inspect the exact Windows installer build script and payload manifest.
   - Determine what optional WhatsApp bridge files are shipped, how GPL/LGPL components are installed, and how opt-in isolation will work.
   - Complete the Python dependency, native-library, model and bundled-asset licence inventory against the exact pinned release.
   - Verify removal boundaries for install-count telemetry and CUA Driver without removing unrelated capabilities.

4. **Prepare controlled source adoption**
   - Confirm the exact upstream tag and commit again.
   - Define the subtree import command, provenance record, preserved notices and repeatable upstream update procedure.
   - Import only after the licence/payload gate is sufficiently closed. Keep all production source and changes inside Assistant_v2.

5. **Establish a Windows baseline**
   - Check the available Windows toolchain and WebView2 runtime.
   - Attempt the smallest reproducible upstream launch/build path first.
   - Capture startup, idle CPU/RAM/process count and first-chat behavior before optimization.
   - Avoid an unnecessarily large test matrix; prioritize high-value checks and clearly report blockers.

6. **Update the project plan**
   - Record decisions, blockers, exact commands and test evidence.
   - Update the roadmap and adoption checklist so the next session starts from verified state.

## Decisions already settled

- Apache-2.0 is HLNA's intended project licence; third-party licences still require independent compliance review.
- Row-Bot v5.4.0 is the approved foundation direction subject to proof-of-fit; LaRuche v1.7.0 remains the fallback if a blocker is found.
- Windows is the only currently available development/test platform. CachyOS/Linux remains a required future target.
- Runtime efficiency and responsiveness matter more than minimizing installer size.
- Local-first, no telemetry, explicit permissions, and a Low Power mode are non-negotiable product requirements.

## User input expected

No decisions are currently required before work can continue. Ask only if a material licensing, product-scope or platform trade-off cannot be resolved from evidence.