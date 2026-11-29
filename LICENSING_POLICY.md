# HLNA Licensing Policy

**Project licence decision:** Apache License 2.0 (Apache-2.0)  
**Decision recorded:** 30 November 2026  
**Status:** Project-level licence selected; third-party distribution audit remains ongoing.

## What this licence covers

HLNA's original code and documentation will be offered under Apache-2.0, subject to the applicable copyright and contribution rights of their authors. Apache-2.0 permits use, modification, redistribution and commercial distribution, subject to its conditions. It also contains an express patent licence with stated limitations.

This project-level choice does **not** relicense third-party software, models, datasets, fonts, media, or other assets included in or obtained by HLNA. Each component keeps the licence and terms that apply to it.

## Third-party compliance rules

Before importing, modifying, bundling, or distributing a component:

1. Identify the exact upstream repository, release/tag, immutable commit, and files being reused.
2. Read the licence and every applicable NOTICE, attribution, model, dataset, and asset term from that exact source snapshot.
3. Record the component, version/commit, origin URL, licence identifier, integration method, modifications, and required notices in `SOURCE_REUSE_REGISTER.md`.
4. Preserve upstream copyright, patent, trademark, attribution, and licence notices as required.
5. Mark modified upstream files clearly, including what HLNA changed and when.
6. Include applicable third-party licence texts and NOTICE attributions in source and binary distributions.
7. Check special obligations for components under copyleft, weak-copyleft, model-specific, data, or other custom terms. Do not assume that a dependency's code licence also covers its model weights or downloaded assets.
8. Do not ship a component until its terms and distribution implications have been reviewed.

When a component has a separate licence or distribution condition, document it separately. If a component's terms conflict with HLNA's intended distribution model or cannot be met, replace it, isolate it, make it optional, or do not distribute it.

## Row-Bot foundation: current preliminary findings

The selected direction is to evaluate and adopt Row-Bot as the starting application, subject to the existing source, security, and proof-of-fit gates. No Row-Bot application source has been copied into HLNA at the time this policy was recorded.

The exact Row-Bot v5.4.0 release snapshot has now been checked: tag `v5.4.0`, commit `29f38e47f76e41ba86e866b5d91454f4fd4899c1`. Its pinned LICENSE is Apache-2.0 and its pinned NOTICE declares additional bundled or optional components under MPL-2.0, MIT, BSD-family, Apache-2.0, LGPL-2.1, CC BY 4.0, CC0, and the NVIDIA Open Model License. It also describes an optional separately executed FFmpeg download with GPL terms. The pinned CUA Driver manifest identifies MIT licensing and a PostHog telemetry endpoint; the install-count feature is on by default when configured. See [ROW_BOT_V5_4_0_SOURCE_AUDIT.md](ROW_BOT_V5_4_0_SOURCE_AUDIT.md) for exact findings and remaining gates.

The exact tag, commit, LICENSE and NOTICE have been verified. Before importing Row-Bot, still audit dependency lockfiles, bundled assets, model weights, optional downloads, and installer contents at that commit. Keep Row-Bot's notices and all applicable third-party notices with the corresponding redistributed components.

- Upstream repository: https://github.com/siddsachar/row-bot
- Upstream licence file: https://github.com/siddsachar/row-bot/blob/main/LICENSE
- Upstream NOTICE file: https://github.com/siddsachar/row-bot/blob/main/NOTICE

## Copyright and contributions

Do not invent a copyright owner or add a blanket copyright assignment. Contributors retain rights in their own contributions unless they separately agree otherwise. Add source-file SPDX headers where appropriate once the repository's contributor and copyright conventions are settled.

This document is an engineering compliance policy, not legal advice. Before a public commercial release, have the final distribution and third-party notices reviewed by a qualified legal professional.
