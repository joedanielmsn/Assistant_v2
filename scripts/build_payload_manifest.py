#!/usr/bin/env python3
"""Hash staged payload files and validate them against a reviewed provenance allowlist.

Allowlist JSON shape:
{
  "schema_version": 1,
  "entries": {
    "relative/path.ext": {
      "payload_profile": "core",
      "source_project": "HLNA",
      "source_revision": "commit-or-exact-version",
      "source_url": "https://...",
      "license_id": "MIT",
      "notice_path": "THIRD_PARTY_NOTICES/path",
      "modification_status": "generated",
      "distribution_decision": "include"
    }
  }
}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath
from typing import Any

REQUIRED_FIELDS = (
    "payload_profile", "source_project", "source_revision",
    "license_id", "notice_path", "modification_status", "distribution_decision",
)
VALID_DECISIONS = {"include", "exclude", "review"}
VALID_MODIFICATIONS = {"unchanged", "modified", "generated", "unknown"}


def digest_file(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            digest.update(chunk)
    return size, digest.hexdigest()


def normalized_relative(path: Path, root: Path) -> str:
    return PurePosixPath(path.relative_to(root).as_posix()).as_posix()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Staged payload directory to inventory")
    parser.add_argument("--allowlist", type=Path, required=True, help="Reviewed JSON provenance allowlist")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/payload-manifest"))
    parser.add_argument("--profile", default="unspecified", help="Default profile label for unmapped files")
    parser.add_argument("--enforce", action="store_true", help="Return failure for any unmapped/review/invalid record")
    args = parser.parse_args()

    root = args.root.resolve()
    allowlist_path = args.allowlist.resolve()
    if not root.is_dir():
        parser.error("payload root does not exist or is not a directory: " + str(root))
    if not allowlist_path.is_file():
        parser.error("allowlist does not exist: " + str(allowlist_path))

    try:
        allowlist = json.loads(allowlist_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        parser.error("could not read allowlist JSON: " + str(exc))
    if allowlist.get("schema_version") != 1 or not isinstance(allowlist.get("entries"), dict):
        parser.error("allowlist must contain schema_version=1 and an entries object")
    entries = allowlist["entries"]

    all_paths = sorted(root.rglob("*"))
    symlinks = [normalized_relative(p, root) for p in all_paths if p.is_symlink()]
    files = [p for p in all_paths if p.is_file() and not p.is_symlink()]
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    invalid: list[str] = []
    for path in files:
        rel = normalized_relative(path, root)
        seen.add(rel)
        size, sha256 = digest_file(path)
        source = entries.get(rel)
        if not isinstance(source, dict):
            source = {}
            status = "unmapped"
        else:
            status = "mapped"
        record = {
            "path": rel,
            "size_bytes": size,
            "sha256": sha256,
            "payload_profile": source.get("payload_profile", args.profile),
            "source_project": source.get("source_project"),
            "source_revision": source.get("source_revision"),
            "source_url": source.get("source_url"),
            "license_id": source.get("license_id"),
            "notice_path": source.get("notice_path"),
            "modification_status": source.get("modification_status", "unknown"),
            "distribution_decision": source.get("distribution_decision", "review"),
            "mapping_status": status,
        }
        missing = [field for field in REQUIRED_FIELDS if not source.get(field)]
        if missing:
            invalid.append(rel + ": missing " + ", ".join(missing))
        if record["distribution_decision"] not in VALID_DECISIONS:
            invalid.append(rel + ": invalid distribution_decision")
        if record["modification_status"] not in VALID_MODIFICATIONS:
            invalid.append(rel + ": invalid modification_status")
        records.append(record)

    if symlinks:
        invalid.extend(path + ": symlink present in staged payload; review target and provenance explicitly" for path in symlinks)
    stale_entries = sorted(set(entries) - seen)
    if stale_entries:
        invalid.extend(path + ": allowlist path not found in staged payload" for path in stale_entries)

    summary = {
        "schema_version": 1,
        "root": str(root),
        "allowlist": str(allowlist_path),
        "file_count": len(records),
        "mapped_count": sum(r["mapping_status"] == "mapped" for r in records),
        "unmapped_count": sum(r["mapping_status"] == "unmapped" for r in records),
        "review_count": sum(r["distribution_decision"] == "review" for r in records),
        "include_count": sum(r["distribution_decision"] == "include" for r in records),
        "exclude_count": sum(r["distribution_decision"] == "exclude" for r in records),
        "invalid_count": len(invalid),
        "symlink_count": len(symlinks),
        "symlinks": symlinks,
        "records": records,
        "validation_errors": invalid,
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "payload-manifest.json"
    md_path = args.output_dir / "payload-manifest.md"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Staged Payload Provenance Manifest", "",
        "- Root: " + str(root),
        "- Files: " + str(len(records)),
        "- Mapped: " + str(summary["mapped_count"]),
        "- Unmapped: " + str(summary["unmapped_count"]),
        "- Include / exclude / review: " + str(summary["include_count"]) + " / " +
            str(summary["exclude_count"]) + " / " + str(summary["review_count"]),
        "- Symlinks requiring manual review: " + str(len(symlinks)),
        "- Validation errors: " + str(len(invalid)), "",
        "| Path | Bytes | SHA-256 | Profile | Decision | Licence | Source | Revision | Notice |",
        "|---|---:|---|---|---|---|---|---|---|",
    ]
    for item in records:
        values = [
            item["path"], str(item["size_bytes"]), item["sha256"],
            str(item["payload_profile"]), str(item["distribution_decision"]),
            str(item["license_id"] or ""), str(item["source_project"] or ""),
            str(item["source_revision"] or ""), str(item["notice_path"] or ""),
        ]
        lines.append("| " + " | ".join(v.replace("|", "\\|").replace("\n", " ") for v in values) + " |")
    lines.extend(["", "## Validation errors", ""])
    lines.extend("- " + error for error in invalid) if invalid else lines.append("- None")
    lines.extend([
        "", "## Release gate", "",
        "This report is informational unless --enforce is supplied. Release enforcement must reject unmapped files, review decisions, missing provenance, invalid metadata, and stale allowlist entries.",
        "Symlinks are not followed or hashed; any staged symlink is a validation error until its target and distribution treatment are explicitly reviewed.", "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote " + str(json_path))
    print("Wrote " + str(md_path))
    print("Files: " + str(len(records)) + "; unmapped: " + str(summary["unmapped_count"]) +
          "; review: " + str(summary["review_count"]) + "; validation errors: " + str(len(invalid)))

    blocked = summary["unmapped_count"] > 0 or summary["review_count"] > 0 or bool(invalid)
    return 1 if args.enforce and blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())
