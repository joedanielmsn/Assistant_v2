# Repository structure

Assistant_v2 is the single home for the complete HLNA product: plans, research, implementation, integrations, build tooling, tests, releases and maintenance.

## Top-level layout

- docs/planning/ — authoritative product plan, implementation blueprint and roadmap.
- docs/architecture/ — architecture, security, resource, lifecycle and capability design.
- docs/research/foundations/ — selected foundation research and adoption/source audits.
- docs/research/candidates/ — alternative assistants, agent runtimes and capability research.
- docs/research/integrations/ — automation, sandbox, packaging and integration investigations.
- docs/governance/ — licence policy, source provenance and reuse register.
- docs/development/ — developer environment and platform-specific build guidance.
- src/hlna/ — HLNA-owned application code and integration layer (create when implementation begins).
- integrations/ — isolated upstream-derived components/adapters where a separate boundary is appropriate.
- scripts/ — repeatable developer, audit, build and maintenance scripts.
- tests/ — automated tests, fixtures and smoke-test harnesses.
- packaging/ — Windows and Linux installer definitions, manifests and signing configuration.
- assets/ — HLNA-owned icons, themes, branding and bundled non-code assets.
- upstream/ — temporary audit-only source references; production source must be brought into this repository with provenance before builds depend on it.
- artifacts/ — generated reports and build outputs; keep generated files out of Git unless explicitly useful and reviewed.

## Placement rules

1. Keep only the README, licence, repository configuration and essential contributor guidance at the root.
2. Do not put generated reports, caches, virtual environments, node_modules, build outputs or local secrets in Git.
3. Keep upstream source provenance and required notices with the copied component. Never silently mix third-party code into HLNA-owned modules.
4. Use platform subfolders under packaging/ and platform-specific scripts only when they genuinely differ.
5. Add a short README to a major source/integration directory when its ownership or build boundary is not obvious.
6. Preserve Git history and exact upstream commit references when moving or importing source.