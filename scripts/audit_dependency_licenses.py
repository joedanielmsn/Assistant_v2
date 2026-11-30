#!/usr/bin/env python3
"""Build a scoped, preliminary licence inventory from lockfiles and installed metadata.

This is an evidence collector, not a legal compatibility checker. By default it
reports lockfile declarations only. Supply --python-site-packages for each
target environment whose installed distributions should be reconciled.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from collections import Counter
from email.message import Message
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any

REVIEW_TERMS = re.compile(
    r"\b(AGPL|GPL|LGPL|MPL|EPL|CDDL|SSPL|BUSL|Elastic|Commons Clause|CC-BY|OFL)\b",
    re.IGNORECASE,
)
UNKNOWN_TERMS = {"", "unknown", "n/a", "none", "other"}


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def scope_for(path: Path, root: Path) -> str:
    """Assign a stable distribution scope from the lockfile's repository path."""
    try:
        rel = path.resolve().relative_to(root.resolve())
    except ValueError:
        rel = path
    joined = "/".join(p.lower() for p in rel.parts[:-1])
    if "whatsapp_bridge" in joined or "whatsapp-bridge" in joined:
        return "optional-whatsapp-bridge"
    if "install-count" in joined or "install_count" in joined:
        return "separate-install-count-service"
    if "railway-relay" in joined or "railway_relay" in joined:
        return "separate-railway-relay-service"
    if "learning" in joined or "training" in joined:
        return "optional-learning-engine"
    if "frontend" in joined:
        return "desktop-frontend"
    if "docs-site" in joined or "docs_site" in joined:
        return "documentation-site"
    if "row-bot" in joined or "row_bot" in joined:
        return "upstream-desktop-runtime"
    return "repository-root-or-unclassified"


def load_installed_metadata(site_packages: list[Path]) -> dict[str, list[Message]]:
    found: dict[str, list[Message]] = {}
    search_paths = [str(p.resolve()) for p in site_packages]
    distributions = (
        importlib_metadata.distributions(path=search_paths)
        if search_paths
        else importlib_metadata.distributions()
    )
    for dist in distributions:
        name = dist.metadata.get("Name")
        if name:
            found.setdefault(norm(name), []).append(dist.metadata)
    return found


def classify_license(value: str) -> str:
    if not value or value.strip().lower() in UNKNOWN_TERMS:
        return "unknown-license"
    if REVIEW_TERMS.search(value):
        return "human-review-required"
    return "declared-license-needs-verification"


def scan_uv_lock(
    path: Path,
    scope: str,
    installed: dict[str, list[Message]],
    has_target_environment: bool,
) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    records: list[dict[str, Any]] = []
    for package in data.get("package", []):
        name = str(package.get("name", ""))
        version = str(package.get("version", ""))
        candidates = installed.get(norm(name), []) if has_target_environment else []
        matching = [m for m in candidates if m.get("Version", "") == version]
        meta = matching[0] if matching else (candidates[0] if candidates else None)
        installed_version = meta.get("Version", "") if meta else ""
        expression = meta.get("License-Expression", "") if meta else ""
        license_text = meta.get("License", "") if meta else ""
        classifiers = meta.get_all("Classifier", []) if meta else []
        license_classifiers = [
            item.split("::", 1)[-1].strip()
            for item in classifiers
            if item.startswith("License ::")
        ]
        declared = expression or license_text or "; ".join(license_classifiers)
        if not has_target_environment:
            status = "locked-not-reconciled-to-environment"
        elif not candidates:
            status = "locked-package-not-installed"
        elif not matching:
            status = "installed-version-mismatch"
        elif not declared:
            status = "installed-metadata-missing-license"
        else:
            status = classify_license(declared)
        records.append({
            "scope": scope,
            "name": name,
            "locked_version": version,
            "installed_version": installed_version,
            "license": declared or "",
            "license_files": meta.get_all("License-File", []) if meta else [],
            "source_lockfile": str(path),
            "evidence": "uv-lock plus installed distribution metadata" if has_target_environment else "uv-lock only",
            "status": status,
        })
    return records


def scan_npm_lock(path: Path, scope: str) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    records: list[dict[str, Any]] = []
    for package_path, package in data.get("packages", {}).items():
        if not package_path:
            continue
        declared = package.get("license", "")
        if isinstance(declared, dict):
            declared = json.dumps(declared, sort_keys=True)
        declared = str(declared or "")
        records.append({
            "scope": scope,
            "name": package_path.removeprefix("node_modules/"),
            "locked_version": str(package.get("version", "")),
            "installed_version": "",
            "license": declared,
            "license_files": [],
            "source_lockfile": str(path),
            "evidence": "package-lock metadata only; package files not inspected",
            "status": classify_license(declared),
        })
    return records


def write_reports(records: list[dict[str, Any]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "dependency-licenses.json"
    md_path = out_dir / "dependency-licenses.md"
    json_path.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    counts = Counter(item["status"] for item in records)
    scopes = Counter(item["scope"] for item in records)
    lines = [
        "# Dependency Licence Inventory",
        "",
        "> Generated from lockfiles and optional installed-package metadata. This is an evidence inventory, not legal advice or an automated compatibility determination.",
        "",
        f"- Package records: **{len(records)}**",
        f"- Status counts: {', '.join(f'{key}: {value}' for key, value in sorted(counts.items()))}",
        f"- Scope counts: {', '.join(f'{key}: {value}' for key, value in sorted(scopes.items()))}",
        "",
        "| Scope | Package | Locked version | Installed version | Licence metadata | Status | Source lockfile |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for item in sorted(records, key=lambda row: (row["scope"], row["source_lockfile"], row["name"].lower())):
        license_value = item["license"].replace("|", "\\|").replace("\n", " ")
        source = item["source_lockfile"].replace("|", "\\|")
        lines.append(
            f"| {item['scope']} | {item['name']} | {item['locked_version']} | "
            f"{item['installed_version'] or '—'} | {license_value or 'Not declared'} | "
            f"{item['status']} | {source} |"
        )
    lines.extend([
        "",
        "## Review guidance",
        "",
        "- locked-not-reconciled-to-environment means the lock entry has not been compared with an explicitly selected installed environment.",
        "- Resolve every missing, unknown, not-installed and version-mismatch record before distribution.",
        "- Treat all copyleft, attribution, font, model, dataset, asset and custom terms as human-review items.",
        "- Lockfile metadata is not the actual licence text. Inspect package files, wheel contents and bundled native libraries.",
        "- Scope labels are path-based hints. Review them and do not interpret a lockfile as proof that a package is shipped.",
        "- This report does not inventory model files, fonts, media, native DLL dependencies or arbitrary bundled assets.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Repository root")
    parser.add_argument("--out", type=Path, default=Path("artifacts/licence-audit"), help="Output directory")
    parser.add_argument(
        "--python-site-packages",
        action="append",
        default=[],
        type=Path,
        metavar="PATH",
        help="Target environment site-packages path; repeat for multiple paths. Omit to report lockfiles only.",
    )
    parser.add_argument(
        "--scope",
        action="append",
        default=[],
        help="Only scan matching lockfile scope label(s); repeat as needed.",
    )
    parser.add_argument(
        "--python-scope",
        help="The single scope represented by the supplied --python-site-packages paths.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    site_packages = [p if p.is_absolute() else root / p for p in args.python_site_packages]
    if site_packages and not args.python_scope:
        parser.error("--python-site-packages requires --python-scope so unrelated lockfiles are not compared with the wrong environment")
    if args.python_scope and not site_packages:
        parser.error("--python-scope requires at least one --python-site-packages path")
    missing_site_packages = [p for p in site_packages if not p.is_dir()]
    if missing_site_packages:
        parser.error("site-packages path does not exist: " + ", ".join(str(p) for p in missing_site_packages))
    has_target_environment = bool(site_packages)
    installed = load_installed_metadata(site_packages)
    records: list[dict[str, Any]] = []

    for lock in sorted(root.rglob("uv.lock")):
        if "node_modules" in lock.parts or ".venv" in lock.parts:
            continue
        scope = scope_for(lock, root)
        if args.scope and scope not in args.scope:
            continue
        scope_has_environment = has_target_environment and scope == args.python_scope
        records.extend(scan_uv_lock(lock, scope, installed, scope_has_environment))

    for lock in sorted(root.rglob("package-lock.json")):
        if "node_modules" in lock.parts:
            continue
        scope = scope_for(lock, root)
        if args.scope and scope not in args.scope:
            continue
        records.extend(scan_npm_lock(lock, scope))

    if not records:
        print("No matching uv.lock or package-lock.json records found.", file=sys.stderr)
        return 2
    out_dir = args.out if args.out.is_absolute() else root / args.out
    write_reports(records, out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
