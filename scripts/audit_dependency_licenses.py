#!/usr/bin/env python3
"""Create a preliminary licence inventory from uv.lock and npm package-lock files.

This script uses only the Python standard library. It reports package metadata
and flags terms that need human review; it is not a legal compatibility checker.
Run from the repository root after installing the relevant locked environments
if you want Python distribution metadata included.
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


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def installed_python_metadata() -> dict[str, Message]:
    found: dict[str, Message] = {}
    for dist in importlib_metadata.distributions():
        name = dist.metadata.get("Name")
        if name:
            found[norm(name)] = dist.metadata
    return found


def classify_license(value: str) -> str:
    if not value:
        return "unknown"
    if REVIEW_TERMS.search(value):
        return "manual-review"
    if value.lower() in {"unknown", "n/a", "none"}:
        return "unknown"
    return "declared-review"
    

def scan_uv_lock(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    installed = installed_python_metadata()
    records: list[dict[str, Any]] = []
    for package in data.get("package", []):
        name = str(package.get("name", ""))
        version = str(package.get("version", ""))
        meta = installed.get(norm(name))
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
        if not meta:
            status = "not-installed"
        elif installed_version != version:
            status = "version-mismatch"
        elif not declared:
            status = "missing-metadata"
        else:
            status = classify_license(declared)
        records.append({
            "name": name,
            "locked_version": version,
            "installed_version": installed_version,
            "license": declared or "",
            "license_files": meta.get_all("License-File", []) if meta else [],
            "source": str(path),
            "status": status,
        })
    return records


def scan_npm_lock(path: Path) -> list[dict[str, Any]]:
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
            "name": package_path.removeprefix("node_modules/"),
            "locked_version": str(package.get("version", "")),
            "installed_version": "",
            "license": declared,
            "license_files": [],
            "source": str(path),
            "status": classify_license(declared) if declared else "missing-metadata",
        })
    return records


def write_reports(records: list[dict[str, Any]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "dependency-licenses.json"
    md_path = out_dir / "dependency-licenses.md"
    json_path.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    counts = Counter(item["status"] for item in records)
    lines = [
        "# Dependency Licence Inventory",
        "",
        "> Generated from lockfiles and locally installed package metadata. This is a preliminary inventory, not legal advice or an automated compatibility determination.",
        "",
        f"- Package records: **{len(records)}**",
        f"- Status counts: {', '.join(f'{key}: {value}' for key, value in sorted(counts.items()))}",
        "",
        "| Package | Locked version | Licence metadata | Status | Source lockfile |",
        "|---|---:|---|---|---|",
    ]
    for item in sorted(records, key=lambda row: (row["source"], row["name"].lower())):
        license_value = item["license"].replace("|", "\\|").replace("\n", " ")
        source = item["source"].replace("|", "\\|")
        lines.append(
            f"| {item['name']} | {item['locked_version']} | {license_value or 'Not declared'} | {item['status']} | {source} |"
        )
    lines.extend([
        "",
        "## Review guidance",
        "",
        "- Resolve every `missing-metadata`, `not-installed`, and `version-mismatch` record before distribution.",
        "- Manually inspect all copyleft, attribution, font, model, dataset, asset, and custom licence terms.",
        "- Check the actual licence text shipped with each package; metadata alone is not sufficient.",
        "- Do not infer that an optional service or model is part of the desktop payload. Check the payload manifest and installer contents.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Repository root (default: current directory)")
    parser.add_argument("--out", type=Path, default=Path("artifacts/licence-audit"), help="Output directory")
    args = parser.parse_args()

    root = args.root.resolve()
    records: list[dict[str, Any]] = []

    for lock in sorted(root.rglob("uv.lock")):
        if "node_modules" not in lock.parts and ".venv" not in lock.parts:
            records.extend(scan_uv_lock(lock))

    for lock in sorted(root.rglob("package-lock.json")):
        if "node_modules" not in lock.parts:
            records.extend(scan_npm_lock(lock))

    if not records:
        print("No uv.lock or package-lock.json files found.", file=sys.stderr)
        return 2

    out_dir = args.out if args.out.is_absolute() else root / args.out
    write_reports(records, out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
