#!/usr/bin/env python3
"""Build a deterministic static Python import graph for selected package roots.

AST-only audit aid: it never imports or executes the audited application.
"""
from __future__ import annotations

import argparse
import ast
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

DEFAULT_ROOTS = (
    "row_bot.app", "row_bot.providers.ollama", "row_bot.models",
    "row_bot.threads", "row_bot.agent", "row_bot.tools",
    "row_bot.knowledge_graph", "row_bot.mcp_client.runtime",
    "row_bot.voice.coordinator",
)


def module_index(source_root: Path) -> dict[str, Path]:
    index: dict[str, Path] = {}
    for path in sorted(source_root.rglob("*.py")):
        if any(part in {".venv", "venv", "__pycache__", "node_modules"} for part in path.parts):
            continue
        parts = list(path.relative_to(source_root).with_suffix("").parts)
        if parts[-1] == "__init__":
            parts.pop()
        if parts:
            index[".".join(parts)] = path
    return index


class ImportVisitor(ast.NodeVisitor):
    def __init__(self, module: str, is_package: bool):
        self.module = module
        self.is_package = is_package
        self.scope = ["module"]
        self.conditional = 0
        self.edges: list[dict[str, Any]] = []

    def add(self, target: str, kind: str, line: int) -> None:
        self.edges.append({
            "source": self.module, "target": target, "kind": kind,
            "line": line, "scope": ".".join(self.scope),
            "conditional": self.conditional > 0,
        })

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.add(alias.name, "import", node.lineno)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        base = ""
        if node.level:
            package = self.module if self.is_package else self.module.rpartition(".")[0]
            bits = package.split(".") if package else []
            base = ".".join(bits[:max(0, len(bits) - node.level + 1)])
            if node.module:
                base = ".".join(x for x in (base, node.module) if x)
        else:
            base = node.module or ""
        self.add(base, "from", node.lineno)
        for alias in node.names:
            if alias.name != "*":
                self.add(".".join(x for x in (base, alias.name) if x), "from-member", node.lineno)

    def scoped(self, node: ast.AST, name: str) -> None:
        self.scope.append(name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.scoped(node, "function:" + node.name)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.scoped(node, "async-function:" + node.name)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scoped(node, "class:" + node.name)

    def visit_If(self, node: ast.If) -> None:
        self.conditional += 1
        self.scoped(node, "conditional")
        self.conditional -= 1

    def visit_Try(self, node: ast.Try) -> None:
        self.conditional += 1
        self.scoped(node, "try")
        self.conditional -= 1

    if hasattr(ast, "TryStar"):
        def visit_TryStar(self, node: ast.AST) -> None:
            self.conditional += 1
            self.scoped(node, "try-star")
            self.conditional -= 1


def resolve_internal(name: str, index: dict[str, Path]) -> str | None:
    candidate = name
    while candidate:
        if candidate in index:
            return candidate
        candidate = candidate.rpartition(".")[0]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=Path("upstream/row-bot/src"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/import-graph"))
    parser.add_argument("--roots", nargs="*", default=list(DEFAULT_ROOTS))
    args = parser.parse_args()
    source_root = args.source_root.resolve()
    if not source_root.is_dir():
        parser.error("source root does not exist: " + str(source_root))

    index = module_index(source_root)
    if not index:
        parser.error("no Python modules found under " + str(source_root))
    missing = [root for root in args.roots if resolve_internal(root, index) is None]
    if missing:
        parser.error("requested roots not found: " + ", ".join(missing))

    edges: list[dict[str, Any]] = []
    parse_errors: list[dict[str, str]] = []
    for module, path in sorted(index.items()):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            parse_errors.append({"module": module, "file": str(path), "error": str(exc)})
            continue
        visitor = ImportVisitor(module, path.name == "__init__.py")
        visitor.visit(tree)
        for edge in visitor.edges:
            internal = resolve_internal(edge["target"], index)
            edge["internal_target"] = internal
            edge["external_top_level"] = None if internal else edge["target"].split(".", 1)[0]
            edges.append(edge)

    adjacency: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        if edge["internal_target"]:
            adjacency[edge["source"]].add(edge["internal_target"])

    closures: dict[str, list[str]] = {}
    for requested in args.roots:
        root = resolve_internal(requested, index)
        seen: set[str] = set()
        queue = deque([root])
        while queue:
            current = queue.popleft()
            if current in seen:
                continue
            seen.add(current)
            queue.extend(sorted(adjacency[current] - seen))
        closures[requested] = sorted(seen)

    try:
        from importlib.metadata import packages_distributions
        package_map = packages_distributions()
    except Exception:
        package_map = {}
    external = sorted({e["external_top_level"] for e in edges if e["external_top_level"]})
    external_map = {name: sorted(package_map.get(name, [])) for name in external}

    result = {
        "schema_version": 1,
        "analysis": "static AST; no application imports executed",
        "source_root": str(source_root),
        "roots": list(args.roots),
        "module_count": len(index),
        "edge_count": len(edges),
        "parse_error_count": len(parse_errors),
        "modules": [{"module": name, "file": path.relative_to(source_root).as_posix()}
                    for name, path in sorted(index.items())],
        "edges": sorted(edges, key=lambda e: (e["source"], e["line"], e["target"], e["kind"])),
        "root_closures": closures,
        "external_top_level_imports": external,
        "installed_distribution_mapping": external_map,
        "parse_errors": parse_errors,
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "row-bot-import-graph.json"
    md_path = args.output_dir / "row-bot-import-graph.md"
    json_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Row-Bot Static Import Graph", "",
        "- Source: " + str(source_root),
        "- Method: Python AST parsing only; audited modules were not imported or executed.",
        "- Python modules indexed: " + str(len(index)),
        "- Import edges: " + str(len(edges)),
        "- Parse errors: " + str(len(parse_errors)), "",
        "## Requested root closures", "",
    ]
    for root, modules in closures.items():
        lines.extend(["### " + root, "", "- Transitive internal modules: " + str(len(modules)), ""])
        lines.extend("- " + module for module in modules)
        lines.append("")
    lines.extend(["## External top-level imports", ""])
    for name in external:
        dists = external_map.get(name, [])
        suffix = " — distributions: " + ", ".join(dists) if dists else " — distribution mapping unavailable"
        lines.append("- " + name + suffix)
    lines.extend(["", "## Parse errors", ""])
    lines.extend("- " + item["module"] + " (" + item["file"] + "): " + item["error"]
                 for item in parse_errors) if parse_errors else lines.append("- None")
    lines.extend([
        "", "## Interpretation notes", "",
        "- conditional=true marks imports inside conditional or try blocks; this is a syntactic hint, not proof of runtime optionality.",
        "- scope identifies module, function, async-function, or class nesting; function-local imports are distinguishable.",
        "- from-member edges are conservative candidates; a member may be an attribute rather than a separately importable module.",
        "- Internal resolution chooses the nearest indexed module/package ancestor; review dynamic imports and namespace packages manually.",
        "- Installed distribution mapping reflects the Python environment running this script; run in a clean environment and compare lockfiles.",
        "- This report is not a clean import probe, runtime dependency trace, or permission to adopt upstream code.", "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote " + str(json_path))
    print("Wrote " + str(md_path))
    print(f"Indexed {len(index)} modules; {len(edges)} edges; {len(parse_errors)} parse errors.")
    return 1 if parse_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
