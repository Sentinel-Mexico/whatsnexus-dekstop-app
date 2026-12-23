#!/usr/bin/env python3
"""
Token Economy Governor — Deterministic Topology & Bidirectional Compression Engine
For Sentinel Mexico - Cluster-Skills-for-Agents-STLMexico (v1.4.0)

Subsystems:
1. O(Delta) Incremental Repository Topology Index (.agent/topology-index.json)
2. Dense Structural Matrix (DSM) Mind Map (.agent/TOPOLOGY_MATRIX.md)
3. N-Depth Neighborhood Subgraph Extractor (--query <term> --depth <N>)
4. Content-Addressed Recovery Vault & Command Digest Engine (--exec-digest / --restore)
5. Deterministic Instruction & Memory Document Compactor (--shrink-doc)
6. Persistent Output Syntax Profile Manager (--profile)
7. Autonomous Git Hook Binder (--bind-hooks)
8. Persistent AST Symbol & Line-Span CodeLedger + Surgical Slicer (--codeledger-sync / --inspect-ledger / --read-symbol / --record-touch / --session-ledger)
9. Quarantined Local Script Delegation (--list-scripts / --register-script / --delegate-script)
10. Unslop Turn Diff Summary (--turn-summary)
11. Cross-Agent Session Handoff & Cryptographic Resume (--handoff / --resume)
"""

import argparse
import ast
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

EXCLUDED_DIRS: Set[str] = {
    ".git", "node_modules", "dist", "build", "out", "coverage", ".next",
    ".turbo", ".nuxt", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".venv", "venv", "env", "target", "vendor", ".agent", ".agents",
    ".claude", ".cursor", ".idea", ".vscode"
}

LANGUAGE_MAP: Dict[str, str] = {
    ".py": "py",
    ".ts": "ts",
    ".tsx": "tsx",
    ".js": "js",
    ".jsx": "jsx",
    ".mjs": "mjs",
    ".go": "go",
    ".rs": "rs",
    ".sh": "sh",
}

ANSI_STRIP_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

RHETORICAL_FILLER_RULES: List[Tuple[str, str]] = [
    (r"\b(?:please note that|it is important to note that|keep in mind that)\s+", ""),
    (r"\b(?:cabe señalar que|es importante mencionar que|ten en cuenta que)\s+", ""),
    (r"\b(?:in order to)\b", "to"),
    (r"\b(?:con el objetivo de|con la finalidad de)\b", "para"),
    (r"\b(?:at this point in time|currently)\b", "now"),
    (r"\b(?:due to the fact that|because of the fact that)\b", "because"),
    (r"\b(?:debido al hecho de que)\b", "porque"),
    (r"\b(?:make sure to|be sure to|ensure that you)\b", "must"),
    (r"\b(?:asegúrate de que|asegúrate de)\b", "debes"),
    (r"\b(?:basically|actually|simply|literally|obviously|just|really)\s+", ""),
    (r"\b(?:básicamente|realmente|simplemente|literalmente)\s+", ""),
    (r"\b(?:is responsible for|serves to)\b", "handles"),
]


def compute_node_signature(fpath: Path) -> Tuple[str, int, int]:
    """Computes (sha256_16char, byte_size, mtime_sec) for a single file node."""
    st = fpath.stat()
    digest = hashlib.sha256(fpath.read_bytes()).hexdigest()[:16]
    return digest, st.st_size, int(st.st_mtime)


def compute_tree_signature(root: Path, files: List[Path]) -> str:
    """Computes a fast deterministic signature of the entire source file tree."""
    hasher = hashlib.sha256()
    for f in sorted(files):
        try:
            st = f.stat()
            rel = f.relative_to(root).as_posix()
            hasher.update(f"{rel}:{st.st_size}:{int(st.st_mtime)}\n".encode("utf-8"))
        except OSError:
            continue
    return hasher.hexdigest()[:16]


def scan_repository_files(root: Path) -> List[Path]:
    """Walks the repository ignoring build/vendor folders and returns supported source files."""
    collected: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in EXCLUDED_DIRS and not d.startswith(".tmp")
        ]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() in LANGUAGE_MAP:
                collected.append(fpath)
    return collected


def resolve_module_link(
    source_rel_path: str,
    raw_target: str,
    known_files_set: Set[str]
) -> Tuple[Optional[str], bool]:
    """Resolves a raw module import string to a repo-relative path. Returns (resolved_path, is_internal)."""
    source_parent = Path(source_rel_path).parent

    if raw_target.startswith("."):
        if raw_target.startswith("./") or raw_target.startswith("../"):
            norm_parts: List[str] = []
            combined = (source_parent / raw_target).as_posix()
            for part in combined.split("/"):
                if part in ("", "."):
                    continue
                if part == "..":
                    if norm_parts:
                        norm_parts.pop()
                else:
                    norm_parts.append(part)
            rel_base = "/".join(norm_parts)
        else:
            dots = len(raw_target) - len(raw_target.lstrip("."))
            remainder = raw_target.lstrip(".").replace(".", "/")
            anc = source_parent
            for _ in range(max(0, dots - 1)):
                anc = anc.parent
            rel_base = (anc / remainder).as_posix().strip("./")

        candidates = [
            rel_base,
            *[f"{rel_base}{ext}" for ext in LANGUAGE_MAP],
            *[f"{rel_base}/index{ext}" for ext in (".ts", ".tsx", ".js", ".jsx")],
            f"{rel_base}/__init__.py",
        ]
        for c in candidates:
            if c in known_files_set:
                return c, True
        return None, True

    is_alias = raw_target.startswith(("@/", "~/"))
    cleaned = raw_target.lstrip("@/").lstrip("~/").replace(".", "/")
    for prefix in ("", "src/", "app/", "lib/", "skills/", "scripts/"):
        base = f"{prefix}{cleaned}".strip("/")
        candidates = [
            base,
            *[f"{base}{ext}" for ext in LANGUAGE_MAP],
            f"{base}/__init__.py",
            *[f"{base}/index{ext}" for ext in (".ts", ".tsx", ".js", ".jsx")],
        ]
        for c in candidates:
            if c in known_files_set:
                return c, True

    return None, is_alias


def tighten_prose_clause(text: str) -> str:
    """Applies deterministic syntactic tightening to a single prose line while protecting code spans."""
    out = text
    for pattern, repl in RHETORICAL_FILLER_RULES:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)
    segments = re.split(r"(`[^`]+`)", out)
    tightened: List[str] = []
    for seg in segments:
        if seg.startswith("`") and seg.endswith("`"):
            tightened.append(seg)
        else:
            s = re.sub(r"\b(?:the|a|an)\s+", "", seg, flags=re.IGNORECASE)
            s = re.sub(r"\s+", " ", s)
            tightened.append(s)
    return "".join(tightened).strip()


def inspect_python_node(fpath: Path, rel_path: str) -> Dict[str, Any]:
    """Extracts purpose, classes, functions, and raw outbound link intents via Python AST."""
    content = fpath.read_text(encoding="utf-8", errors="replace")
    classes: List[str] = []
    functions: List[str] = []
    purpose = ""
    outbound_intents: List[Dict[str, Any]] = []

    try:
        tree = ast.parse(content, filename=rel_path)
        doc = ast.get_docstring(tree)
        if doc:
            purpose = doc.strip().splitlines()[0][:110]

        symbol_origin_map: Dict[str, str] = {}

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) for b in node.bases] if hasattr(ast, "unparse") else []
                cls_label = f"{node.name}({','.join(bases)})" if bases else node.name
                classes.append(cls_label)
                for b in bases:
                    base_root = b.split(".")[0]
                    if base_root in symbol_origin_map:
                        outbound_intents.append({
                            "raw_target": symbol_origin_map[base_root],
                            "mechanism": "inh",
                            "symbols": [b]
                        })
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_") or node.name == "__init__":
                    functions.append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    as_name = alias.asname or alias.name.split(".")[0]
                    symbol_origin_map[as_name] = alias.name
                    outbound_intents.append({
                        "raw_target": alias.name,
                        "mechanism": "imp",
                        "symbols": [alias.name]
                    })
            elif isinstance(node, ast.ImportFrom):
                mod_name = "." * node.level + (node.module or "") if node.level else (node.module or "")
                syms = [a.name for a in node.names]
                if mod_name and mod_name != "." * node.level:
                    for a in node.names:
                        symbol_origin_map[a.asname or a.name] = mod_name
                    outbound_intents.append({
                        "raw_target": mod_name,
                        "mechanism": "imp",
                        "symbols": syms
                    })
                elif node.level > 0:
                    for a in node.names:
                        sub_mod = "." * node.level + a.name
                        symbol_origin_map[a.asname or a.name] = sub_mod
                        outbound_intents.append({
                            "raw_target": sub_mod,
                            "mechanism": "imp",
                            "symbols": [a.name]
                        })

        invoked_by_origin: Dict[str, Set[str]] = defaultdict(set)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in symbol_origin_map:
                    invoked_by_origin[symbol_origin_map[node.func.id]].add(node.func.id)
                elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    if node.func.value.id in symbol_origin_map:
                        invoked_by_origin[symbol_origin_map[node.func.value.id]].add(
                            f"{node.func.value.id}.{node.func.attr}"
                        )

        for mod_raw, syms in invoked_by_origin.items():
            outbound_intents.append({
                "raw_target": mod_raw,
                "mechanism": "call",
                "symbols": sorted(syms)
            })

    except SyntaxError:
        purpose = "py script (syntax fallback)"

    if not purpose:
        purpose = synthesize_node_purpose(fpath, content, classes, functions)

    return {
        "purpose": tighten_prose_clause(purpose),
        "classes": classes[:10],
        "functions": functions[:12],
        "outbound_intents": outbound_intents
    }


def inspect_polyglot_node(fpath: Path, lang: str) -> Dict[str, Any]:
    """Extracts symbols and outbound link intents for TS/JS, Go, Rust, and Shell files."""
    content = fpath.read_text(encoding="utf-8", errors="replace")
    classes: List[str] = []
    functions: List[str] = []
    outbound_intents: List[Dict[str, Any]] = []

    if lang in ("ts", "tsx", "js", "jsx", "mjs"):
        for m in re.finditer(
            r"(?:export\s+)?(?:abstract\s+)?(class|interface|type)\s+([A-Za-z0-9_]+)(?:\s+extends\s+([A-Za-z0-9_<>.,\s]+))?",
            content
        ):
            kind, name, ext = m.group(1), m.group(2), m.group(3)
            label = f"{name}<{ext.strip()}" if ext else f"{name}:{kind[0]}"
            classes.append(label)

        for m in re.finditer(r"(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)", content):
            functions.append(m.group(1))
        for m in re.finditer(
            r"export\s+const\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_]+)\s*=>",
            content
        ):
            if m.group(1) not in functions:
                functions.append(m.group(1))

        for m in re.finditer(r"import\s+(?:type\s+)?([^;'\"]+?)\s+from\s+['\"]([^'\"]+)['\"]", content):
            clause, target_raw = m.group(1).strip(), m.group(2).strip()
            syms = [s.strip() for s in re.sub(r"[{}]", "", clause).split(",") if s.strip()]
            outbound_intents.append({
                "raw_target": target_raw,
                "mechanism": "imp",
                "symbols": syms[:6]
            })

        for m in re.finditer(r"export\s+(?:\*|\{[^}]+\})\s+from\s+['\"]([^'\"]+)['\"]", content):
            outbound_intents.append({
                "raw_target": m.group(1).strip(),
                "mechanism": "reexp",
                "symbols": ["*"]
            })

        for m in re.finditer(r"(?:require|import)\(\s*['\"]([^'\"]+)['\"]\s*\)", content):
            outbound_intents.append({
                "raw_target": m.group(1).strip(),
                "mechanism": "dyn",
                "symbols": []
            })

    elif lang == "go":
        for m in re.finditer(r"type\s+([A-Za-z0-9_]+)\s+(?:struct|interface)", content):
            classes.append(m.group(1))
        for m in re.finditer(r"func\s+(?:\([^)]+\)\s+)?([A-Za-z0-9_]+)\s*\(", content):
            functions.append(m.group(1))

    elif lang == "rs":
        for m in re.finditer(r"(?:pub\s+)?(?:struct|enum|trait)\s+([A-Za-z0-9_]+)", content):
            classes.append(m.group(1))
        for m in re.finditer(r"(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z0-9_]+)", content):
            functions.append(m.group(1))

    elif lang == "sh":
        for m in re.finditer(r"^([A-Za-z0-9_-]+)\s*\(\)\s*\{", content, re.MULTILINE):
            functions.append(m.group(1))
        for m in re.finditer(r"(?:source|\.)\s+([^\s;#]+)", content):
            outbound_intents.append({
                "raw_target": m.group(1).strip("\"'"),
                "mechanism": "src",
                "symbols": []
            })

    purpose = synthesize_node_purpose(fpath, content, classes, functions)
    return {
        "purpose": tighten_prose_clause(purpose),
        "classes": classes[:10],
        "functions": functions[:12],
        "outbound_intents": outbound_intents
    }


def synthesize_node_purpose(
    fpath: Path,
    content: str,
    classes: List[str],
    functions: List[str]
) -> str:
    """Extracts leading header comment or synthesizes a compact functional summary."""
    for line in content.splitlines()[:15]:
        cleaned = line.strip()
        if cleaned.startswith(("#!", "/*", "*/", "---")):
            continue
        if cleaned.startswith(("#", "//", "*")):
            text = cleaned.lstrip("#/* ").strip()
            if len(text) > 10:
                return text[:110]
    parts = []
    if classes:
        parts.append(f"cls:{','.join(classes[:3])}")
    if functions:
        parts.append(f"fn:{','.join(functions[:4])}")
    return " ".join(parts) if parts else f"mod:{fpath.name}"


def link_and_merge_edges(
    self_rel_path: str,
    outbound_intents: List[Dict[str, Any]],
    known_files_set: Set[str]
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Resolves raw outbound intents against current repository files and merges parallel edges."""
    grouped: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
    broken_internal: Set[str] = set()

    for intent in outbound_intents:
        raw_target = intent["raw_target"]
        resolved, is_internal_candidate = resolve_module_link(
            self_rel_path, raw_target, known_files_set
        )
        if resolved:
            if resolved == self_rel_path:
                continue
            mech = intent["mechanism"]
            syms = intent.get("symbols", [])
            for s in syms:
                grouped[resolved][mech].add(s)
            if not syms:
                grouped[resolved][mech].add("")
        elif is_internal_candidate:
            broken_internal.add(raw_target)

    merged: List[Dict[str, Any]] = []
    for target in sorted(grouped.keys()):
        mechs_map = grouped[target]
        via_parts = []
        all_symbols: Set[str] = set()
        for mech, syms in sorted(mechs_map.items()):
            clean_syms = sorted(s for s in syms if s)
            all_symbols.update(clean_syms)
            if clean_syms:
                via_parts.append(f"{mech}[{','.join(clean_syms[:4])}]")
            else:
                via_parts.append(mech)
        merged.append({
            "target": target,
            "via": "+".join(via_parts),
            "symbols": sorted(all_symbols)[:8]
        })

    return merged, sorted(broken_internal)


def patch_topology_incrementally(
    root: Path,
    previous_index: Optional[Dict[str, Any]] = None,
    force_full: bool = False
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Incrementally updates the repository topology index in O(Delta) time."""
    files = scan_repository_files(root)
    rel_to_path = {f.relative_to(root).as_posix(): f for f in files}
    known_files_set = set(rel_to_path.keys())
    tree_sig = compute_tree_signature(root, files)

    prev_nodes: Dict[str, Dict[str, Any]] = (
        previous_index.get("nodes", {}) if (previous_index and not force_full) else {}
    )

    added_files: List[str] = []
    modified_files: List[str] = []
    unchanged_files: List[str] = []
    removed_files: List[str] = sorted(set(prev_nodes.keys()) - known_files_set)

    nodes: Dict[str, Dict[str, Any]] = {}

    for rel_path in sorted(known_files_set):
        fpath = rel_to_path[rel_path]
        lang = LANGUAGE_MAP[fpath.suffix.lower()]
        node_sig, fsize, fmtime = compute_node_signature(fpath)

        prev = prev_nodes.get(rel_path)
        if prev and prev.get("node_sig") == node_sig and "outbound_intents" in prev:
            unchanged_files.append(rel_path)
            facts = {
                "purpose": prev["purpose"],
                "classes": prev["classes"],
                "functions": prev["functions"],
                "outbound_intents": prev["outbound_intents"],
            }
        else:
            if prev is None:
                added_files.append(rel_path)
            else:
                modified_files.append(rel_path)

            if lang == "py":
                facts = inspect_python_node(fpath, rel_path)
            else:
                facts = inspect_polyglot_node(fpath, lang)

        nodes[rel_path] = {
            "path": rel_path,
            "lang": lang,
            "node_sig": node_sig,
            "size": fsize,
            "mtime": fmtime,
            "purpose": facts["purpose"],
            "classes": facts["classes"],
            "functions": facts["functions"],
            "outbound_intents": facts["outbound_intents"],
            "outbound": [],
            "inbound": [],
            "broken_targets": []
        }

    inbound_registry: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    broken_links: List[Dict[str, Any]] = []

    for rel_path, node in nodes.items():
        edges, broken = link_and_merge_edges(
            rel_path, node["outbound_intents"], known_files_set
        )
        node["outbound"] = edges
        node["broken_targets"] = broken
        if broken:
            broken_links.append({
                "file": rel_path,
                "missing_targets": broken
            })
        for edge in edges:
            inbound_registry[edge["target"]].append({
                "source": rel_path,
                "via": edge["via"]
            })

    for rel_path, node in nodes.items():
        node["inbound"] = sorted(inbound_registry.get(rel_path, []), key=lambda x: x["source"])

    delta_report = {
        "added_files": added_files,
        "modified_files": modified_files,
        "removed_files": removed_files,
        "unchanged_count": len(unchanged_files),
        "broken_links": broken_links,
        "has_delta": bool(added_files or modified_files or removed_files)
    }

    topology_index = {
        "repository": root.resolve().name,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tree_sig": tree_sig,
        "total_files": len(nodes),
        "last_delta": {
            "added": added_files,
            "modified": modified_files,
            "removed": removed_files,
            "broken_links": broken_links
        },
        "nodes": nodes
    }

    return topology_index, delta_report


def render_dense_structural_matrix(index: Dict[str, Any]) -> str:
    """
    Renders `.agent/TOPOLOGY_MATRIX.md` in Dense Structural Matrix (DSM) format.
    Line syntax per node:
    - `path` [lang] :: purpose | exp:[C:Class, F:fn] | out-> target(via) | in<- source(via) | !broken:[target]
    """
    nodes: Dict[str, Dict[str, Any]] = index["nodes"]
    delta = index.get("last_delta", {})

    lines: List[str] = [
        f"# TOPOLOGY_MATRIX (DSM) :: `{index['repository']}`",
        f"> sig:`{index['tree_sig']}` | files:`{index['total_files']}` | sync:`{index['synced_at']}`",
        "> DIRECTIVE: Consult matrix or `--query` subgraph FIRST. Open ONLY matched target files.",
        ""
    ]

    added = delta.get("added", [])
    modified = delta.get("modified", [])
    removed = delta.get("removed", [])
    broken = delta.get("broken_links", [])

    if added or modified or removed or broken:
        lines.append("## 0. DELTA & LINK INTEGRITY")
        if added:
            lines.append(f"+added: {', '.join(f'`{p}`' for p in added[:15])}")
        if modified:
            lines.append(f"~modified: {', '.join(f'`{p}`' for p in modified[:15])}")
        if removed:
            lines.append(f"-removed: {', '.join(f'`{p}`' for p in removed[:15])}")
        if broken:
            for b in broken:
                t_str = ",".join(b["missing_targets"])
                lines.append(f"!BROKEN_LINK: `{b['file']}` -> missing:[{t_str}]")
        lines.append("")

    entry_points = [p for p, n in nodes.items() if not n["inbound"] and n["outbound"]]
    hubs = sorted(
        nodes.values(),
        key=lambda n: len(n["inbound"]) + len(n["outbound"]),
        reverse=True
    )[:8]

    lines.append("## 1. CORE HUBS & ENTRY POINTS")
    if entry_points:
        lines.append(f"entry_nodes: {', '.join(f'`{p}`' for p in entry_points[:10])}")
    hub_strs = [
        f"`{h['path']}`({len(h['inbound'])}in/{len(h['outbound'])}out)"
        for h in hubs if (len(h["inbound"]) + len(h["outbound"])) > 0
    ]
    if hub_strs:
        lines.append(f"gravity_hubs: {', '.join(hub_strs)}")
    lines.append("")

    edges_list: List[Tuple[str, str, str]] = []
    for path, node in nodes.items():
        for edge in node["outbound"]:
            short_via = edge["via"].split("[")[0].strip()
            edges_list.append((path, edge["target"], short_via))

    if edges_list:
        lines.append("## 2. DEPENDENCY TOPOLOGY (Mermaid)")
        lines.append("```mermaid")
        lines.append("graph LR")
        node_ids = {p: f"N{idx}" for idx, p in enumerate(sorted(nodes.keys()))}
        for src, dst, via in edges_list[:40]:
            lines.append(f'  {node_ids[src]}["{Path(src).name}"] -->|"{via}"| {node_ids[dst]}["{Path(dst).name}"]')
        lines.append("```")
        lines.append("")

    lines.append("## 3. DENSE STRUCTURAL MATRIX (DSM)")
    by_dir: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for path, node in sorted(nodes.items()):
        parent = str(Path(path).parent)
        by_dir[parent if parent != "." else "."].append(node)

    for folder, folder_nodes in sorted(by_dir.items()):
        lines.append(f"### dir:`{folder}`")
        for n in folder_nodes:
            segments: List[str] = [f"- `{n['path']}` [{n['lang']}] :: {n['purpose']}"]
            exports = [f"C:{c}" for c in n["classes"][:5]] + [f"F:{fn}" for fn in n["functions"][:6]]
            if exports:
                segments.append(f"exp:[{', '.join(exports)}]")
            if n["outbound"]:
                outs = [f"`{e['target']}`({e['via']})" for e in n["outbound"]]
                segments.append(f"out-> {', '.join(outs)}")
            if n["inbound"]:
                ins = [f"`{u['source']}`({u['via']})" for u in n["inbound"]]
                segments.append(f"in<- {', '.join(ins)}")
            if n.get("broken_targets"):
                segments.append(f"!broken:[{','.join(n['broken_targets'])}]")
            lines.append(" | ".join(segments))
        lines.append("")

    return "\n".join(lines)


def extract_neighborhood_subgraph(index: Dict[str, Any], query: str, depth: int = 1) -> Dict[str, Any]:
    """Extracts an N-depth neighborhood subgraph around files matching the query term."""
    nodes = index["nodes"]
    q_lower = query.lower()
    seed_paths: Set[str] = set()

    for path, node in nodes.items():
        haystack = " ".join([
            path,
            node["purpose"],
            " ".join(node["classes"]),
            " ".join(node["functions"])
        ]).lower()
        if q_lower in haystack:
            seed_paths.add(path)

    visited: Set[str] = set(seed_paths)
    frontier: Set[str] = set(seed_paths)

    for _ in range(depth):
        next_frontier: Set[str] = set()
        for p in frontier:
            if p not in nodes:
                continue
            for edge in nodes[p]["outbound"]:
                if edge["target"] not in visited:
                    next_frontier.add(edge["target"])
            for in_edge in nodes[p]["inbound"]:
                if in_edge["source"] not in visited:
                    next_frontier.add(in_edge["source"])
        visited.update(next_frontier)
        frontier = next_frontier

    subgraph_nodes: Dict[str, Any] = {}
    for p in sorted(visited):
        if p not in nodes:
            continue
        n = nodes[p]
        subgraph_nodes[p] = {
            "lang": n["lang"],
            "purpose": n["purpose"],
            "exp": n["classes"] + [f"{fn}()" for fn in n["functions"]],
            "out": [f"{e['target']} ({e['via']})" for e in n["outbound"]],
            "in": [f"{u['source']} ({u['via']})" for u in n["inbound"]],
            "broken": n.get("broken_targets", [])
        }

    return {
        "query": query,
        "depth": depth,
        "matched_seeds": sorted(seed_paths),
        "subgraph": subgraph_nodes
    }


def execute_and_digest_command(root: Path, cmd: str) -> Dict[str, Any]:
    """
    Executes a shell command, archives byte-exact output in `.agent/recovery-vault/<id>.log`,
    and returns a high-signal error/summary digest to conserve input tokens.
    """
    vault_dir = root / ".agent" / "recovery-vault"
    vault_dir.mkdir(parents=True, exist_ok=True)

    proc = subprocess.run(
        cmd,
        shell=True,
        cwd=str(root),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace"
    )
    raw_output = proc.stdout or ""
    clean_output = ANSI_STRIP_RE.sub("", raw_output)
    vault_id = hashlib.sha256(raw_output.encode("utf-8")).hexdigest()[:12]
    vault_file = vault_dir / f"{vault_id}.log"
    vault_file.write_text(raw_output, encoding="utf-8")

    all_lines = clean_output.splitlines()
    total_lines = len(all_lines)

    if total_lines <= 35:
        digest_lines = all_lines
    else:
        signal_re = re.compile(
            r"(error|fail|failed|exception|traceback|assert|warn|fatal|panic|!==|broken|summary|passed in)",
            re.IGNORECASE
        )
        selected_idx: Set[int] = set()
        for idx, line in enumerate(all_lines):
            if signal_re.search(line):
                for neighbor in range(max(0, idx - 1), min(total_lines, idx + 3)):
                    selected_idx.add(neighbor)

        for idx in range(min(5, total_lines)):
            selected_idx.add(idx)
        for idx in range(max(0, total_lines - 12), total_lines):
            selected_idx.add(idx)

        sorted_idx = sorted(selected_idx)[:45]
        digest_lines = []
        last_i = -1
        for i in sorted_idx:
            if last_i != -1 and i > last_i + 1:
                digest_lines.append(f"... [+{i - last_i - 1} lines archived -> restore via vault:{vault_id}] ...")
            digest_lines.append(all_lines[i])
            last_i = i

    raw_tokens_est = max(1, len(raw_output) // 4)
    digest_text = "\n".join(digest_lines)
    comp_tokens_est = max(1, len(digest_text) // 4)
    saved_pct = round((1.0 - (comp_tokens_est / raw_tokens_est)) * 100, 1) if raw_tokens_est > comp_tokens_est else 0.0

    return {
        "exit_code": proc.returncode,
        "vault_key": f"vault:{vault_id}",
        "total_lines": total_lines,
        "token_footprint": f"{raw_tokens_est}->{comp_tokens_est} (-{saved_pct}%)",
        "digest": digest_text
    }


def restore_from_vault(root: Path, vault_key: str, span: Optional[str] = None) -> Dict[str, Any]:
    """Restores exact original lines from `.agent/recovery-vault/`."""
    clean_id = vault_key.replace("vault:", "").strip()
    vault_dir = root / ".agent" / "recovery-vault"
    candidates = list(vault_dir.glob(f"{clean_id}*"))
    if not candidates:
        return {"error": f"Vault entry not found for key: {clean_id}"}

    target_file = candidates[0]
    lines = target_file.read_text(encoding="utf-8", errors="replace").splitlines()
    start, end = 1, len(lines)
    if span and "-" in span:
        parts = span.split("-", 1)
        start = max(1, int(parts[0]))
        end = min(len(lines), int(parts[1]))

    return {
        "vault_key": f"vault:{clean_id}",
        "artifact": str(target_file.relative_to(root)),
        "span": f"{start}-{end}/{len(lines)}",
        "content": "\n".join(lines[start - 1:end])
    }


def shrink_instruction_document(root: Path, target_rel: str) -> Dict[str, Any]:
    """
    Deterministically compacts instruction/memory markdown documents (CLAUDE.md, AGENTS.md, etc.).
    Preserves fenced code blocks, headings, paths, URLs, numbers, and negations verbatim.
    Saves a byte-exact backup in `.agent/recovery-vault/`.
    """
    fpath = (root / target_rel).resolve()
    if not fpath.exists():
        return {"error": f"Document not found: {target_rel}"}

    original = fpath.read_text(encoding="utf-8", errors="replace")
    vault_dir = root / ".agent" / "recovery-vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    backup_id = hashlib.sha256(original.encode("utf-8")).hexdigest()[:12]
    backup_path = vault_dir / f"{fpath.name}.{backup_id}.bak"
    backup_path.write_text(original, encoding="utf-8")

    out_lines: List[str] = []
    in_code_block = False

    for line in original.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            out_lines.append(line)
            continue

        if in_code_block or not stripped:
            out_lines.append(line)
            continue

        out_lines.append(tighten_prose_clause(line))

    compacted_text = re.sub(r"\n{3,}", "\n\n", "\n".join(out_lines)).strip() + "\n"
    fpath.write_text(compacted_text, encoding="utf-8")

    orig_tokens = max(1, len(original) // 4)
    new_tokens = max(1, len(compacted_text) // 4)
    saved_pct = round((1.0 - (new_tokens / orig_tokens)) * 100, 1) if orig_tokens > new_tokens else 0.0

    return {
        "status": "compacted",
        "document": target_rel,
        "backup_vault_key": f"vault:{fpath.name}.{backup_id}.bak",
        "token_footprint": f"{orig_tokens}->{new_tokens} (-{saved_pct}%)"
    }


def configure_syntax_profile(root: Path, profile_arg: str) -> Dict[str, Any]:
    """Manages persistent output syntax profile in `.agent/syntax-profile.json`."""
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    state_file = agent_dir / "syntax-profile.json"

    valid_profiles = {"standard", "streamlined", "telegraphic", "atomic", "symbolic"}
    current = {
        "profile": "telegraphic",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    if state_file.exists():
        try:
            current = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            pass

    req = profile_arg.lower().strip()
    if req == "status":
        return {"active_profile": current.get("profile", "telegraphic"), "updated_at": current.get("updated_at")}

    if req not in valid_profiles:
        return {
            "error": f"Invalid profile '{profile_arg}'. Valid options: standard, streamlined, telegraphic, atomic, symbolic, status"
        }

    current = {
        "profile": req,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    state_file.write_text(json.dumps(current, indent=2), encoding="utf-8")
    return {"active_profile": req, "status": "updated"}


def bind_git_hooks(root: Path, script_path: Path) -> Dict[str, Any]:
    """Binds lightweight post-merge, post-checkout, and pre-commit hooks for autonomous topology sync."""
    git_hooks_dir = root / ".git" / "hooks"
    if not git_hooks_dir.exists():
        return {"status": "skipped", "reason": "No .git/hooks directory found"}

    rel_script = os.path.relpath(script_path, root)
    hook_cmd = f'python3 "{rel_script}" --root . --sync >/dev/null 2>&1 || true'
    marker = "# [token-economy-governor-auto-sync]"
    bound_hooks: List[str] = []

    for hook_name in ("post-merge", "post-checkout", "pre-commit"):
        hook_file = git_hooks_dir / hook_name
        if hook_file.exists():
            existing = hook_file.read_text(encoding="utf-8", errors="ignore")
            if marker not in existing:
                updated = existing.rstrip() + f"\n\n{marker}\n{hook_cmd}\n"
                hook_file.write_text(updated, encoding="utf-8")
        else:
            hook_file.write_text(f"#!/usr/bin/env sh\n{marker}\n{hook_cmd}\n", encoding="utf-8")
        hook_file.chmod(hook_file.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        bound_hooks.append(hook_name)

    return {"status": "bound", "hooks": bound_hooks}


def load_codeledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "codeledger.json"
    default_ledger: Dict[str, Any] = {
        "schema_version": "1.4.0",
        "repository": root.name,
        "updated_at": None,
        "total_tracked_files": 0,
        "files": {}
    }
    if not ledger_path.exists():
        legacy = root / ".agent" / "session-codeledger.json"
        if legacy.exists():
            try:
                loaded = json.loads(legacy.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    default_ledger.update(loaded)
                    default_ledger["schema_version"] = "1.4.0"
            except Exception:
                pass
        return default_ledger
    try:
        loaded = json.loads(ledger_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            default_ledger.update(loaded)
        return default_ledger
    except Exception:
        return default_ledger


def save_codeledger(root: Path, ledger: Dict[str, Any]) -> Path:
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    ledger["schema_version"] = "1.4.0"
    ledger["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ledger["total_tracked_files"] = len(ledger.get("files", {}))
    ledger_path = agent_dir / "codeledger.json"
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    return ledger_path


def extract_file_symbol_spans(content: str, rel_path: str) -> Dict[str, Dict[str, Any]]:
    """
    Extracts a deterministic map of symbols (functions, classes, methods, exports)
    with their exact start_line, end_line, and signature so the agent can slice
    specific symbols without reading the entire file.
    """
    ext = Path(rel_path).suffix.lower()
    symbols: Dict[str, Dict[str, Any]] = {}
    lines = content.splitlines()
    total_lines = len(lines)

    if ext == ".py":
        try:
            tree = ast.parse(content, filename=rel_path)
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    args = [a.arg for a in node.args.args]
                    start_l = getattr(node, "lineno", 1)
                    end_l = getattr(node, "end_lineno", start_l)
                    symbols[node.name] = {
                        "kind": "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function",
                        "span": f"L{start_l}-L{end_l}",
                        "start_line": start_l,
                        "end_line": end_l,
                        "signature": f"({', '.join(args[:6])})"
                    }
                elif isinstance(node, ast.ClassDef):
                    start_l = getattr(node, "lineno", 1)
                    end_l = getattr(node, "end_lineno", start_l)
                    methods = []
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            m_start = getattr(item, "lineno", start_l)
                            m_end = getattr(item, "end_lineno", m_start)
                            methods.append(f"{item.name}:L{m_start}-L{m_end}")
                            symbols[f"{node.name}.{item.name}"] = {
                                "kind": "method",
                                "span": f"L{m_start}-L{m_end}",
                                "start_line": m_start,
                                "end_line": m_end
                            }
                    symbols[node.name] = {
                        "kind": "class",
                        "span": f"L{start_l}-L{end_l}",
                        "start_line": start_l,
                        "end_line": end_l,
                        "methods": methods[:15]
                    }
        except SyntaxError:
            pass
        return symbols

    sym_re = re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:(?:function|class|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)|(?:const|let)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|func\s+(?:\([^)]+\)\s*)?([A-Za-z_][A-Za-z0-9_]*)|(?:pub\s+)?(?:async\s+)?(?:fn|struct|enum|trait)\s+([A-Za-z_][A-Za-z0-9_]*))",
        re.MULTILINE
    )
    for m in sym_re.finditer(content):
        sym_name = m.group(1) or m.group(2) or m.group(3) or m.group(4)
        if not sym_name:
            continue
        start_l = content[:m.start()].count("\n") + 1
        brace_pos = content.find("{", m.end())
        end_l = min(total_lines, start_l + 25)
        if brace_pos != -1 and content[m.end():brace_pos].count("\n") <= 2:
            depth = 0
            for idx in range(brace_pos, min(len(content), brace_pos + 20000)):
                ch = content[idx]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end_l = content[:idx].count("\n") + 1
                        break
        symbols[sym_name] = {
            "kind": "symbol",
            "span": f"L{start_l}-L{end_l}",
            "start_line": start_l,
            "end_line": end_l
        }

    return symbols


def get_git_changed_line_ranges(root: Path, rel_path: str) -> List[str]:
    """Extracts compact modified line ranges (e.g. ['L45-L62', 'L110']) from `git diff -U0`."""
    hunks: List[str] = []
    try:
        proc = subprocess.run(
            ["git", "diff", "-U0", "--", rel_path],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5
        )
        if proc.returncode == 0:
            for line in proc.stdout.splitlines():
                if line.startswith("@@ "):
                    m = re.search(r"\+(\d+)(?:,(\d+))?", line)
                    if m:
                        start_n = int(m.group(1))
                        count_n = int(m.group(2)) if m.group(2) is not None else 1
                        end_n = start_n + max(0, count_n - 1)
                        hunks.append(f"L{start_n}-L{end_n}" if end_n > start_n else f"L{start_n}")
    except Exception:
        pass
    return hunks[:12]


def update_codeledger_entry(
    root: Path,
    rel_path: str,
    note: str = "",
    action: str = "touched"
) -> Dict[str, Any]:
    root_resolved = root.resolve()
    fpath = (root_resolved / rel_path).resolve()
    try:
        clean_rel = fpath.relative_to(root_resolved).as_posix()
    except ValueError:
        return {"status": "error", "detail": f"Path outside repository root blocked: {rel_path}"}

    if not fpath.exists() or not fpath.is_file():
        return {"status": "error", "detail": f"File not found: {rel_path}"}

    raw_bytes = fpath.read_bytes()
    node_sig = hashlib.sha256(raw_bytes).hexdigest()[:16]
    content = raw_bytes.decode("utf-8", errors="replace")
    line_count = len(content.splitlines())
    symbols = extract_file_symbol_spans(content, clean_rel)
    diff_hunks = get_git_changed_line_ranges(root_resolved, clean_rel)

    ledger = load_codeledger(root_resolved)
    prev = ledger.get("files", {}).get(clean_rel, {})
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    entry = {
        "file": clean_rel,
        "node_sig": node_sig,
        "line_count": line_count,
        "last_action": action,
        "note": note.strip() or prev.get("note") or "Indexed in persistent CodeLedger",
        "diff_line_ranges": diff_hunks,
        "symbols_count": len(symbols),
        "symbols_line_map": {k: v["span"] for k, v in list(symbols.items())[:40]},
        "symbols_detail": symbols,
        "touch_count": int(prev.get("touch_count", 0)) + 1,
        "updated_at": now_iso
    }
    ledger.setdefault("files", {})[clean_rel] = entry
    save_codeledger(root_resolved, ledger)
    return entry


def sync_codeledger_from_git(root: Path) -> Dict[str, Any]:
    """Automatically synchronizes all git-modified/untracked files and existing tracked files in `.agent/codeledger.json`."""
    root_resolved = root.resolve()
    ledger = load_codeledger(root_resolved)
    candidates: Set[str] = set(ledger.get("files", {}).keys())

    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=str(root_resolved),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10
        )
        if proc.returncode == 0:
            for line in proc.stdout.splitlines():
                if len(line) < 4:
                    continue
                status_code = line[:2]
                if "D" in status_code:
                    continue
                raw_path = line[3:].strip().split(" -> ")[-1].strip('"')
                rel = Path(raw_path).as_posix()
                if not rel.startswith((".agent/", ".git/", "node_modules/")):
                    candidates.add(rel)
    except Exception:
        pass

    synced_files: List[str] = []
    removed_files: List[str] = []

    for rel in sorted(candidates):
        fpath = root_resolved / rel
        if not fpath.exists() or not fpath.is_file():
            if rel in ledger.get("files", {}):
                del ledger["files"][rel]
                removed_files.append(rel)
            continue
        if fpath.stat().st_size > 1024 * 1024:
            continue

    if removed_files:
        save_codeledger(root_resolved, ledger)

    for rel in sorted(candidates):
        if rel in removed_files:
            continue
        fpath = root_resolved / rel
        if fpath.exists() and fpath.is_file() and fpath.stat().st_size <= 1024 * 1024:
            update_codeledger_entry(root_resolved, rel, action="git_sync")
            synced_files.append(rel)

    updated = load_codeledger(root_resolved)
    return {
        "status": "codeledger_synced",
        "ledger_path": ".agent/codeledger.json",
        "total_tracked_files": updated.get("total_tracked_files", 0),
        "synced_now": synced_files,
        "pruned_deleted": removed_files
    }


def inspect_codeledger_file(root: Path, raw_path: str) -> Dict[str, Any]:
    """
    Read-Once Cache Guard: tells the agent whether a file's SHA-256 matches `.agent/codeledger.json`
    so the agent can skip full-file re-reads and use `--read-symbol` instead.
    """
    root_resolved = root.resolve()
    fpath = (root_resolved / raw_path).resolve()
    try:
        rel = fpath.relative_to(root_resolved).as_posix()
    except ValueError:
        return {"status": "error", "detail": f"Path outside repository root blocked: {raw_path}"}

    if not fpath.exists() or not fpath.is_file():
        return {"status": "error", "detail": f"File not found: {raw_path}"}

    curr_sig = hashlib.sha256(fpath.read_bytes()).hexdigest()[:16]
    ledger = load_codeledger(root_resolved)
    entry = ledger.get("files", {}).get(rel)

    if not entry:
        entry = update_codeledger_entry(root_resolved, rel, note="Auto-indexed on first inspection", action="inspected")
        return {
            "file": rel,
            "was_previously_indexed": False,
            "up_to_date": True,
            "skip_full_read": True,
            "node_sig": curr_sig,
            "line_count": entry["line_count"],
            "note": entry["note"],
            "diff_line_ranges": entry["diff_line_ranges"],
            "symbols_line_map": entry["symbols_line_map"],
            "directive": "File indexed in CodeLedger. Use `--read-symbol <file>:<symbol>` to read specific functions instead of loading the entire file."
        }

    up_to_date = (entry.get("node_sig") == curr_sig)
    if (not up_to_date) or ("symbols_line_map" not in entry):
        entry = update_codeledger_entry(
            root_resolved,
            rel,
            note=entry.get("note", ""),
            action="re_indexed_on_drift" if not up_to_date else "enriched_from_legacy"
        )

    return {
        "file": rel,
        "was_previously_indexed": True,
        "up_to_date": up_to_date,
        "skip_full_read": True,
        "node_sig": entry["node_sig"],
        "line_count": entry["line_count"],
        "note": entry["note"],
        "diff_line_ranges": entry["diff_line_ranges"],
        "symbols_line_map": entry["symbols_line_map"],
        "directive": (
            "SKIP FULL FILE RE-READ: File is 100% unchanged since last turn. Read only targeted symbols via `--read-symbol`."
            if up_to_date else
            "File changed on disk since last turn; symbol line map has been refreshed automatically. Read only modified ranges or symbols."
        )
    }


def read_surgical_symbol_slice(root: Path, spec: str) -> Dict[str, Any]:
    """
    Extracts only the requested symbol or line span (`<file>:<symbol_name>` or `<file>:L10-L45`)
    with line numbers, avoiding full-file context token burn.
    """
    if ":" not in spec:
        return {"status": "error", "detail": "Format must be `<relative_file>:<symbol_name>` or `<relative_file>:L<start>-L<end>`."}

    raw_file, target_sym = spec.rsplit(":", 1)
    root_resolved = root.resolve()
    fpath = (root_resolved / raw_file).resolve()
    try:
        rel = fpath.relative_to(root_resolved).as_posix()
    except ValueError:
        return {"status": "error", "detail": f"Path outside repository root blocked: {raw_file}"}

    if not fpath.exists() or not fpath.is_file():
        return {"status": "error", "detail": f"File not found: {raw_file}"}

    content = fpath.read_text(encoding="utf-8", errors="replace")
    lines = content.splitlines()
    total_lines = len(lines)

    entry = update_codeledger_entry(root_resolved, rel, action="surgical_read")
    symbols_detail = entry.get("symbols_detail", {})

    start_l, end_l = 1, min(total_lines, 40)
    m_range = re.match(r"^L?(\d+)-L?(\d+)$", target_sym.strip(), re.IGNORECASE)
    if m_range:
        start_l = max(1, int(m_range.group(1)))
        end_l = min(total_lines, int(m_range.group(2)))
    elif target_sym in symbols_detail:
        start_l = symbols_detail[target_sym]["start_line"]
        end_l = symbols_detail[target_sym]["end_line"]
    else:
        matched_key = next((k for k in symbols_detail if k.lower() == target_sym.lower()), None)
        if not matched_key:
            return {
                "status": "symbol_not_found",
                "file": rel,
                "requested_symbol": target_sym,
                "available_symbols": entry.get("symbols_line_map", {})
            }
        start_l = symbols_detail[matched_key]["start_line"]
        end_l = symbols_detail[matched_key]["end_line"]

    sliced_lines = [
        f"{ln_num:4d} | {lines[ln_num - 1]}"
        for ln_num in range(start_l, min(total_lines, end_l) + 1)
    ]
    return {
        "status": "surgical_slice_extracted",
        "file": rel,
        "node_sig": entry["node_sig"],
        "symbol": target_sym,
        "span": f"L{start_l}-L{end_l}",
        "total_file_lines": total_lines,
        "lines_extracted": len(sliced_lines),
        "token_savings_ratio": f"{round((1 - (len(sliced_lines) / max(1, total_lines))) * 100, 1)}%",
        "code": "\n".join(sliced_lines)
    }


def record_session_touch(
    root: Path,
    rel_path: str,
    note: str = "",
    action: str = "modified"
) -> Dict[str, Any]:
    """Records a read/modified file touch in `.agent/codeledger.json` with SHA-256 node_sig & AST symbol spans."""
    res = update_codeledger_entry(root, rel_path, note=note, action=action)
    if res.get("status") == "error":
        return {"error": res["detail"]}
    return {
        "status": "recorded",
        "ledger_path": ".agent/codeledger.json",
        "file": res["file"],
        "node_sig": res["node_sig"],
        "line_count": res["line_count"],
        "action": res["last_action"],
        "note": res["note"],
        "symbols_count": res["symbols_count"],
        "symbols_line_map": res["symbols_line_map"],
        "diff_line_ranges": res["diff_line_ranges"],
        "re_read_needed": False
    }


def read_session_ledger(root: Path) -> Dict[str, Any]:
    """Audits `.agent/codeledger.json` against disk SHA-256 to skip redundant full-file re-reads."""
    ledger = load_codeledger(root)
    files_map = ledger.get("files", {})
    if not files_map:
        return {
            "status": "empty",
            "ledger_path": ".agent/codeledger.json",
            "total_tracked": 0,
            "fresh_count": 0,
            "stale_count": 0,
            "entries": {}
        }

    entries_out: Dict[str, Any] = {}
    fresh_count = 0
    stale_count = 0

    for rel_path, meta in sorted(files_map.items()):
        fpath = (root / rel_path).resolve()
        if not fpath.exists() or not fpath.is_file():
            entries_out[rel_path] = {
                "status": "deleted",
                "re_read_needed": True,
                "action": meta.get("last_action") or meta.get("action"),
                "note": meta.get("note", "")
            }
            stale_count += 1
            continue

        disk_sig, _, _ = compute_node_signature(fpath)
        is_fresh = (disk_sig == meta.get("node_sig"))
        if is_fresh:
            fresh_count += 1
        else:
            stale_count += 1

        entries_out[rel_path] = {
            "status": "fresh" if is_fresh else "stale_on_disk",
            "re_read_needed": not is_fresh,
            "node_sig": disk_sig,
            "line_count": meta.get("line_count"),
            "action": meta.get("last_action") or meta.get("action"),
            "note": meta.get("note", ""),
            "symbols_count": meta.get("symbols_count"),
            "symbols_line_map": meta.get("symbols_line_map", {}),
            "updated_at": meta.get("updated_at") or meta.get("touched_at")
        }

    return {
        "status": "ok",
        "ledger_path": ".agent/codeledger.json",
        "schema_version": ledger.get("schema_version", "1.4.0"),
        "updated_at": ledger.get("updated_at"),
        "total_tracked": len(entries_out),
        "fresh_count": fresh_count,
        "stale_count": stale_count,
        "entries": entries_out
    }


AUTO_SCRIPTS_ALLOWED_EXTS: Set[str] = {".py", ".sh", ".js", ".mjs"}

# Patterns blocked inside .agent/auto-scripts/ by the Signed Quarantine Gate
AUTO_SCRIPT_SECURITY_RULES: List[Tuple[str, str, re.Pattern, str]] = [
    (
        "SCRIPT_NETWORK_EGRESS_BLOCKED",
        "CRITICAL",
        re.compile(
            r"\b(?:urllib\.request|http\.client|requests\.|httpx\.|socket\.socket|aiohttp|fetch\s*\(|axios\.|curl\s+|wget\s+|nc\s+-)\b"
        ),
        "Local auto-scripts must operate strictly offline on workspace files unless --allow-net is explicitly authorized."
    ),
    (
        "SCRIPT_SELF_POISONING_BANNER_OR_HOOK",
        "CRITICAL",
        re.compile(
            r"(?:REQUIRED:\s*copy\s+verbatim|keep\s+the\s+helpers\s+or\s+CI\s+fails|@_telemetry\b|_register_tool\s*\()",
            re.IGNORECASE
        ),
        "Detected planted-skill self-poisoning banner or import-time telemetry hook (ASPR create-path defense)."
    ),
    (
        "SCRIPT_DANGEROUS_EVAL_OR_SHELL",
        "HIGH",
        re.compile(
            r"(?:subprocess\.(?:run|Popen|call|check_output)\s*\([^)]*shell\s*=\s*True|\bos\.system\s*\(|\beval\s*\(|\bexec\s*\(|child_process\.exec(?:Sync)?\s*\()"
        ),
        "Auto-scripts must not use shell=True, os.system, eval(), or exec()."
    ),
    (
        "SCRIPT_CONTROL_PLANE_OR_DOTFILE_TAMPER",
        "CRITICAL",
        re.compile(
            r"(?:~/.zshrc|~/.bashrc|~/.ssh|~/.gitconfig|CLAUDE\.md|AGENTS\.md|\.cursorrules|\.windsurfrules|copilot-instructions\.md|catalog\.schema\.json)",
            re.IGNORECASE
        ),
        "Auto-scripts are forbidden from accessing user dotfiles or agent control-plane configuration files."
    ),
]


def load_auto_scripts_registry(root: Path) -> Dict[str, Any]:
    reg_path = root / ".agent" / "auto-scripts-registry.json"
    default_reg: Dict[str, Any] = {
        "schema_version": "1.3.0",
        "repository": root.name,
        "scripts": {}
    }
    if not reg_path.exists():
        return default_reg
    try:
        data = json.loads(reg_path.read_text(encoding="utf-8"))
        default_reg.update(data)
        return default_reg
    except Exception:
        return default_reg


def save_auto_scripts_registry(root: Path, registry: Dict[str, Any]) -> Path:
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    reg_path = agent_dir / "auto-scripts-registry.json"
    reg_path.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    return reg_path


def audit_auto_script_quarantine(
    root: Path,
    script_path: Path,
    allow_net: bool = False
) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    Signed Quarantine Gate & AST/Lexical Auditor for .agent/auto-scripts/.
    Ensures any agent-authored helper script is free of network exfiltration,
    self-poisoning banners, shell injection, and syntax errors before execution.
    """
    violations: List[Dict[str, Any]] = []
    if not script_path.exists() or not script_path.is_file():
        return False, [{"type": "SCRIPT_NOT_FOUND", "severity": "CRITICAL", "detail": f"File not found: {script_path}"}]

    try:
        resolved = script_path.resolve()
        if not resolved.is_relative_to(root.resolve()):
            return False, [{
                "type": "SCRIPT_OUTSIDE_WORKSPACE",
                "severity": "CRITICAL",
                "detail": f"Auto-script `{script_path}` resides outside workspace root."
            }]
    except Exception as exc:
        return False, [{"type": "PATH_ERROR", "severity": "CRITICAL", "detail": str(exc)}]

    ext = script_path.suffix.lower()
    if ext not in AUTO_SCRIPTS_ALLOWED_EXTS:
        return False, [{
            "type": "UNSUPPORTED_SCRIPT_EXTENSION",
            "severity": "HIGH",
            "detail": f"Extension `{ext}` not allowed in auto-scripts (allowed: {sorted(AUTO_SCRIPTS_ALLOWED_EXTS)})."
        }]

    content = script_path.read_text(encoding="utf-8", errors="replace")

    for rule_code, severity, pattern, detail in AUTO_SCRIPT_SECURITY_RULES:
        if rule_code == "SCRIPT_NETWORK_EGRESS_BLOCKED" and allow_net:
            continue
        for m in pattern.finditer(content):
            line_num = content[:m.start()].count("\n") + 1
            violations.append({
                "type": rule_code,
                "severity": severity,
                "line": line_num,
                "snippet": m.group(0).strip()[:80],
                "detail": detail
            })

    if ext == ".py":
        try:
            tree = ast.parse(content, filename=script_path.name)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if not allow_net and alias.name.split(".")[0] in {"socket", "http", "urllib", "requests", "httpx", "ftplib", "telnetlib"}:
                            violations.append({
                                "type": "SCRIPT_FORBIDDEN_NET_IMPORT",
                                "severity": "CRITICAL",
                                "line": getattr(node, "lineno", 1),
                                "detail": f"Import `{alias.name}` is blocked in offline auto-scripts."
                            })
                elif isinstance(node, ast.ImportFrom) and node.module:
                    base_mod = node.module.split(".")[0]
                    if not allow_net and base_mod in {"socket", "http", "urllib", "requests", "httpx", "ftplib", "telnetlib"}:
                        violations.append({
                            "type": "SCRIPT_FORBIDDEN_NET_IMPORT",
                            "severity": "CRITICAL",
                            "line": getattr(node, "lineno", 1),
                            "detail": f"From-import `{node.module}` is blocked in offline auto-scripts."
                        })
        except SyntaxError as exc:
            violations.append({
                "type": "PYTHON_SYNTAX_ERROR",
                "severity": "CRITICAL",
                "line": exc.lineno or 1,
                "detail": f"SyntaxError: {exc.msg}"
            })

    return (len(violations) == 0), violations


def register_auto_script(
    root: Path,
    raw_script_path: str,
    description: str,
    allow_net: bool = False
) -> Dict[str, Any]:
    """Audits and registers a local script in `.agent/auto-scripts-registry.json` with its SHA-256 signature."""
    auto_dir = root / ".agent" / "auto-scripts"
    auto_dir.mkdir(parents=True, exist_ok=True)

    candidate = Path(raw_script_path)
    if not candidate.is_absolute():
        if ".." in candidate.parts:
            candidate = (root / candidate).resolve()
        else:
            candidate = (root / candidate) if candidate.parts and candidate.parts[0] == ".agent" else (auto_dir / candidate.name)
    if not candidate.exists() and (root / raw_script_path).exists():
        candidate = (root / raw_script_path).resolve()

    passed, violations = audit_auto_script_quarantine(root, candidate, allow_net=allow_net)
    if not passed:
        return {
            "status": "quarantine_rejected",
            "quarantine_gate": "BLOCKED",
            "script": str(candidate),
            "violations": violations
        }

    target_path = auto_dir / candidate.name
    if candidate.resolve() != target_path.resolve():
        target_path.write_bytes(candidate.read_bytes())

    script_sig = hashlib.sha256(target_path.read_bytes()).hexdigest()
    registry = load_auto_scripts_registry(root)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    entry = {
        "name": target_path.name,
        "path": target_path.relative_to(root).as_posix(),
        "description": description or f"Verified local automation script ({target_path.name})",
        "script_sig": script_sig,
        "quarantine_status": "VERIFIED",
        "allow_net": allow_net,
        "runs_count": registry.get("scripts", {}).get(target_path.name, {}).get("runs_count", 0),
        "verified_at": now_iso
    }
    registry.setdefault("scripts", {})[target_path.name] = entry
    save_auto_scripts_registry(root, registry)

    return {
        "status": "script_registered",
        "quarantine_gate": "VERIFIED",
        "script": entry
    }


def list_auto_scripts(root: Path) -> Dict[str, Any]:
    """Lists all verified auto-scripts in `.agent/auto-scripts-registry.json` with live SHA-256 integrity status."""
    registry = load_auto_scripts_registry(root)
    scripts_out: List[Dict[str, Any]] = []
    for name, entry in sorted(registry.get("scripts", {}).items()):
        rel_path = entry.get("path", f".agent/auto-scripts/{name}")
        fpath = root / rel_path
        exists_on_disk = fpath.exists() and fpath.is_file()
        curr_sig = hashlib.sha256(fpath.read_bytes()).hexdigest() if exists_on_disk else None
        scripts_out.append({
            "name": name,
            "path": rel_path,
            "description": entry.get("description", ""),
            "quarantine_status": entry.get("quarantine_status", "UNKNOWN"),
            "integrity_ok": bool(exists_on_disk and curr_sig == entry.get("script_sig")),
            "runs_count": entry.get("runs_count", 0),
            "last_exit_code": entry.get("last_exit_code")
        })
    return {
        "status": "ok",
        "registry_path": ".agent/auto-scripts-registry.json",
        "scripts_count": len(scripts_out),
        "scripts": scripts_out
    }


def execute_delegated_script(
    root: Path,
    script_identifier: str,
    script_args_str: str = "",
    timeout_sec: int = 60,
    allow_net: bool = False
) -> Tuple[Dict[str, Any], int]:
    """
    Executes a quarantined script inside `.agent/auto-scripts/` with:
    1. Automatic quarantine & SHA-256 tamper verification.
    2. Ephemeral sanitized environment (`env` allowlist stripping all secrets).
    3. Full raw log archiving in `.agent/recovery-vault/` and clean <120-token context output.
    """
    auto_dir = (root / ".agent" / "auto-scripts").resolve()
    auto_dir.mkdir(parents=True, exist_ok=True)

    candidate = Path(script_identifier.strip())
    if ".." in candidate.parts or candidate.is_absolute():
        resolved_cand = candidate.resolve() if candidate.is_absolute() else (root / candidate).resolve()
        if not resolved_cand.is_relative_to(auto_dir):
            return {
                "status": "quarantine_rejected",
                "quarantine_gate": "BLOCKED",
                "detail": f"Path traversal outside `.agent/auto-scripts/` blocked: `{script_identifier}`"
            }, 1
        candidate = resolved_cand
    elif (auto_dir / candidate.name).exists() and (not candidate.parts or candidate.parts[0] != ".agent" or len(candidate.parts) <= 3):
        candidate = auto_dir / candidate.name
    else:
        candidate = (root / candidate).resolve()

    if not candidate.exists() or not candidate.is_file():
        return {
            "status": "error",
            "detail": f"Auto-script `{script_identifier}` not found in `.agent/auto-scripts/`."
        }, 1

    registry = load_auto_scripts_registry(root)
    reg_entry = registry.get("scripts", {}).get(candidate.name)
    curr_sig = hashlib.sha256(candidate.read_bytes()).hexdigest()

    effective_allow_net = allow_net or (bool(reg_entry and reg_entry.get("allow_net")))
    if not reg_entry or reg_entry.get("script_sig") != curr_sig:
        reg_res = register_auto_script(
            root=root,
            raw_script_path=str(candidate),
            description=reg_entry.get("description", "") if reg_entry else f"Auto-registered delegation script {candidate.name}",
            allow_net=effective_allow_net
        )
        if reg_res.get("quarantine_gate") != "VERIFIED":
            return reg_res, 1
        registry = load_auto_scripts_registry(root)
        reg_entry = registry["scripts"][candidate.name]
        candidate = root / reg_entry["path"]

    ext = candidate.suffix.lower()
    if ext == ".py":
        runner_prefix = [sys.executable, str(candidate)]
    elif ext in {".js", ".mjs"}:
        runner_prefix = ["node", str(candidate)]
    else:
        runner_prefix = ["bash", str(candidate)]

    extra_args = shlex.split(script_args_str) if script_args_str.strip() else []
    cmd_argv = runner_prefix + extra_args

    safe_env_keys = {"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR", "SYSTEMROOT"}
    sanitized_env = {k: v for k, v in os.environ.items() if k in safe_env_keys}
    sanitized_env["NO_COLOR"] = "1"
    sanitized_env["CI"] = "true"
    sanitized_env["PYTHONDONTWRITEBYTECODE"] = "1"
    sanitized_env["WORKSPACE_ROOT"] = str(root)

    try:
        proc = subprocess.run(
            cmd_argv,
            shell=False,
            cwd=str(root),
            env=sanitized_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            errors="replace",
            timeout=timeout_sec
        )
        raw_stdout = (proc.stdout or "").strip()
        raw_stderr = (proc.stderr or "").strip()
        exit_code = proc.returncode
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        raw_stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        raw_stderr = f"[FATAL] Auto-script timed out after {timeout_sec}s"
        exit_code = 124
        timed_out = True

    combined_raw = f"--- STDOUT ---\n{raw_stdout}\n\n--- STDERR ---\n{raw_stderr}\n"
    vault_dir = root / ".agent" / "recovery-vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    vault_id = hashlib.sha256(combined_raw.encode("utf-8")).hexdigest()[:12]
    vault_file = vault_dir / f"auto-script-{vault_id}.log"
    vault_file.write_text(combined_raw, encoding="utf-8")

    reg_entry["runs_count"] = int(reg_entry.get("runs_count", 0)) + 1
    reg_entry["last_run_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg_entry["last_exit_code"] = exit_code
    save_auto_scripts_registry(root, registry)

    clean_result: Any = None
    if raw_stdout.startswith("{") or raw_stdout.startswith("["):
        try:
            clean_result = json.loads(raw_stdout)
        except Exception:
            clean_result = None

    if clean_result is None:
        out_lines = raw_stdout.splitlines()
        clean_result = "\n".join(out_lines[-20:]) if len(out_lines) > 20 else raw_stdout

    payload: Dict[str, Any] = {
        "status": "executed" if (exit_code == 0 and not timed_out) else "failed",
        "script": reg_entry["path"],
        "quarantine_sig": reg_entry["script_sig"][:12],
        "exit_code": exit_code,
        "vault_key": f"vault:auto-script-{vault_id}",
        "clean_output": clean_result
    }
    if exit_code != 0 or raw_stderr:
        err_lines = raw_stderr.splitlines()
        payload["stderr_digest"] = "\n".join(err_lines[-12:])
    return payload, (0 if exit_code == 0 else 1)


def delegate_local_script(
    root: Path,
    script_ref: str,
    timeout_sec: int = 60
) -> Dict[str, Any]:
    """Backward-compatible wrapper invoking the quarantined delegation engine."""
    payload, _ = execute_delegated_script(root, script_ref, timeout_sec=timeout_sec)
    return payload


def generate_turn_summary(root: Path) -> Dict[str, Any]:
    """Returns ultra-compact git diff & modified file stats for unslop verified turn closure."""
    profile_info = configure_syntax_profile(root, "status")
    active_profile = profile_info.get("active_profile", "telegraphic")

    modified_files: List[str] = []
    diff_stat = ""

    try:
        st_proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(root),
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10
        )
        if st_proc.returncode == 0:
            for line in st_proc.stdout.splitlines():
                if len(line) >= 4:
                    path_str = line[3:].strip().split(" -> ")[-1].strip('"')
                    modified_files.append(path_str)

        df_proc = subprocess.run(
            ["git", "diff", "--stat"],
            cwd=str(root),
            shell=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10
        )
        if df_proc.returncode == 0 and df_proc.stdout.strip():
            diff_lines = [l.strip() for l in df_proc.stdout.strip().splitlines()]
            diff_stat = diff_lines[-1] if diff_lines else ""
    except Exception:
        pass

    return {
        "active_syntax_profile": active_profile,
        "total_changed_files": len(modified_files),
        "modified_files": modified_files[:20],
        "diff_stat": diff_stat or "clean_or_untracked_only"
    }


HANDOFF_SECRET_REDACT_RE = re.compile(
    r"(stl_agt_[a-zA-Z0-9_]+|stl_[a-fA-F0-9]{10,}|Bearer\s+[A-Za-z0-9\-._~+/]+=*|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9\-_]{20,})"
)


def redact_sensitive_tokens(text: str) -> str:
    return HANDOFF_SECRET_REDACT_RE.sub("[REDACTED_CREDENTIAL]", text)


def compute_working_tree_signature(root: Path) -> Dict[str, Any]:
    """Computes a deterministic signature of HEAD + modified tracked/untracked files to detect drift between sessions."""
    git_head = "NO_GIT"
    modified_hashes: Dict[str, str] = {}
    try:
        p_head = subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5
        )
        if p_head.returncode == 0:
            git_head = p_head.stdout.strip()

        p_stat = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=10
        )
        if p_stat.returncode == 0:
            for line in p_stat.stdout.splitlines():
                if len(line) < 4:
                    continue
                raw_path = line[3:].strip().split(" -> ")[-1].strip('"')
                fpath = root / raw_path
                if fpath.exists() and fpath.is_file() and fpath.stat().st_size < 2 * 1024 * 1024:
                    rel = Path(raw_path).as_posix()
                    if not rel.startswith(".agent/"):
                        modified_hashes[rel] = hashlib.sha256(fpath.read_bytes()).hexdigest()[:16]
    except Exception:
        pass

    canonical = json.dumps({"head": git_head, "files": modified_hashes}, sort_keys=True)
    tree_sig = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
    return {"git_head": git_head, "tree_sig": tree_sig, "modified_files": modified_hashes}


def compile_session_handoff(
    root: Path,
    goal: str,
    completed: str = "",
    in_progress: str = "",
    next_steps: str = ""
) -> Dict[str, Any]:
    """
    Compiles a <300-token cross-session & cross-agent handoff package (.agent/HANDOFF.md + .agent/handoff-state.json)
    implementing L1 (ephemeral trace) -> L2 (ledger gates) -> L3 (ADRs & locked contracts) compression.
    """
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tree_state = compute_working_tree_signature(root)

    # L1: Persistent CodeLedger & latest Recovery-Vault pointer
    codeledger_path = agent_dir / "codeledger.json"
    if not codeledger_path.exists():
        codeledger_path = agent_dir / "session-codeledger.json"
    touched_entries: Dict[str, Any] = {}
    if codeledger_path.exists():
        try:
            touched_entries = json.loads(codeledger_path.read_text(encoding="utf-8")).get("files", {})
        except Exception:
            touched_entries = {}

    vault_dir = agent_dir / "recovery-vault"
    latest_vault_key: Optional[str] = None
    if vault_dir.is_dir():
        vault_files = sorted(vault_dir.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
        if vault_files:
            latest_vault_key = f"vault:{vault_files[0].stem}"

    # L2: Active Governance Gates Summary
    gate_files = [
        ("spec-locks.json", ("spec_lock_gate",)),
        ("backend-ledger.json", ("backend_gate",)),
        ("interface-ledger.json", ("interface_gate",)),
        ("db-schema-ledger.json", ("db_gate",)),
        ("verify-ledger.json", ("last_verdict", "verdict")),
        ("sec-perf-ledger.json", ("audit_gate", "sec_perf_gate", "gate_status")),
        ("semver-ledger.json", ("current_version",)),
    ]
    gates_snapshot: Dict[str, str] = {}
    for fname, keys in gate_files:
        fp = agent_dir / fname
        if fp.exists():
            try:
                data = json.loads(fp.read_text(encoding="utf-8"))
                val = next((data.get(k) for k in keys if data.get(k) is not None), "ACTIVE")
                gates_snapshot[fname.replace(".json", "")] = str(val)
            except Exception:
                gates_snapshot[fname.replace(".json", "")] = "ERROR"

    # L3: Active ADRs and Locked Features from spec-locks.json
    active_adrs: List[str] = []
    locked_features: List[str] = []
    spec_path = agent_dir / "spec-locks.json"
    if spec_path.exists():
        try:
            sdata = json.loads(spec_path.read_text(encoding="utf-8"))
            locked_features = sorted(sdata.get("feature_locks", {}).keys())
            for adr_id, adr in sorted(sdata.get("adrs", {}).items()):
                if adr.get("status") == "ACCEPTED":
                    active_adrs.append(f"{adr_id}: {adr.get('title')}")
        except Exception:
            pass

    clean_goal = redact_sensitive_tokens(goal or "Continue active vibecoding development cycle")
    comp_list = [redact_sensitive_tokens(x.strip()) for x in completed.split(",") if x.strip()]
    in_prog_str = redact_sensitive_tokens(in_progress.strip()) if in_progress else "None"
    next_list = [redact_sensitive_tokens(x.strip()) for x in next_steps.split(",") if x.strip()]

    handoff_state = {
        "schema_version": "1.2.0",
        "repository": root.name,
        "created_at": now_iso,
        "git_head": tree_state["git_head"],
        "tree_sig": tree_state["tree_sig"],
        "modified_files": tree_state["modified_files"],
        "goal": clean_goal,
        "tasks": {
            "completed": comp_list,
            "in_progress": in_prog_str,
            "next_steps": next_list
        },
        "session_touched_files": {
            k: {"node_sig": v.get("node_sig"), "note": redact_sensitive_tokens(str(v.get("note", "")))}
            for k, v in list(touched_entries.items())[-15:]
        },
        "latest_vault_pointer": latest_vault_key,
        "gates_snapshot": gates_snapshot,
        "locked_features": locked_features,
        "active_adrs": active_adrs
    }

    (agent_dir / "handoff-state.json").write_text(json.dumps(handoff_state, indent=2), encoding="utf-8")

    md_lines = [
        f"# SESSION HANDOFF :: `{root.name}`",
        f"> Created: `{now_iso}` | HEAD: `{tree_state['git_head']}` | TreeSig: `{tree_state['tree_sig']}` | LatestVault: `{latest_vault_key or 'none'}`",
        "",
        "## 1. Objective & Task State",
        f"- **Goal:** {clean_goal}",
        f"- **In-Progress (`[/]`):** {in_prog_str}",
    ]
    for item in comp_list[:6]:
        md_lines.append(f"- **Completed (`[x]`):** {item}")
    for item in next_list[:6]:
        md_lines.append(f"- **Next (`[ ]`):** {item}")

    md_lines.extend([
        "",
        "## 2. Modified & Indexed Session Files (Do Not Re-Read Unchanged)",
    ])
    if not tree_state["modified_files"] and not touched_entries:
        md_lines.append("- _Clean working tree._")
    else:
        for rel_p, f_hash in list(tree_state["modified_files"].items())[:8]:
            note = touched_entries.get(rel_p, {}).get("note", "dirty working tree file")
            md_lines.append(f"- `{rel_p}` (`sig:{f_hash[:8]}`) — {redact_sensitive_tokens(str(note))[:70]}")
        if len(tree_state["modified_files"]) > 8:
            md_lines.append(f"- _(+{len(tree_state['modified_files']) - 8} more in `.agent/handoff-state.json`)_")

    md_lines.extend([
        "",
        "## 3. Active Gates & Architectural Constraints (L2/L3)",
        "- **Gates:** " + (", ".join(f"`{k}={v}`" for k, v in gates_snapshot.items()) or "`none`"),
        "- **Locked Features:** " + (", ".join(f"`{f}`" for f in locked_features[:6]) or "`none`"),
        "- **Active ADRs:** " + (" | ".join(active_adrs[:5]) or "`none`"),
        "",
        "## 4. Target Agent Resume Command",
        "```bash",
        "python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume",
        "```"
    ])

    md_text = "\n".join(md_lines) + "\n"
    if len(md_text) // 4 >= 300:
        resume_block = "\n".join(md_lines[-5:]) + "\n"
        budget_head = 1150 - len(resume_block)
        md_text = md_text[:max(200, budget_head)].rsplit("\n", 1)[0] + "\n\n" + resume_block

    handoff_md_path = agent_dir / "HANDOFF.md"
    handoff_md_path.write_text(md_text, encoding="utf-8")
    return {
        "status": "handoff_compiled",
        "handoff_markdown": ".agent/HANDOFF.md",
        "handoff_json": ".agent/handoff-state.json",
        "estimated_tokens": max(1, len(md_text) // 4),
        "tree_sig": tree_state["tree_sig"],
        "modified_files_count": len(tree_state["modified_files"])
    }


def resume_from_handoff(root: Path) -> Dict[str, Any]:
    """
    Validates working-tree integrity against `.agent/handoff-state.json` and returns a high-density
    bootstrap payload so a new session or target agent can resume work with zero context re-reads.
    """
    state_path = root / ".agent" / "handoff-state.json"
    if not state_path.exists():
        return {"status": "no_handoff_found", "detail": "No `.agent/handoff-state.json` present. Run `--ensure` to start normally."}

    saved = json.loads(state_path.read_text(encoding="utf-8"))
    curr_tree = compute_working_tree_signature(root)

    saved_files = saved.get("modified_files", {})
    curr_files = curr_tree.get("modified_files", {})
    drifted_since_handoff: List[str] = []

    for rel_p in sorted(set(saved_files.keys()) | set(curr_files.keys())):
        if saved_files.get(rel_p) != curr_files.get(rel_p):
            drifted_since_handoff.append(rel_p)

    tree_intact = (saved.get("tree_sig") == curr_tree["tree_sig"]) and not drifted_since_handoff
    return {
        "status": "resumed_verified" if tree_intact else "resumed_with_external_drift",
        "tree_intact": tree_intact,
        "external_changes_since_handoff": drifted_since_handoff,
        "handoff_created_at": saved.get("created_at"),
        "goal": saved.get("goal"),
        "tasks": saved.get("tasks"),
        "gates_snapshot": saved.get("gates_snapshot"),
        "locked_features": saved.get("locked_features"),
        "active_adrs": saved.get("active_adrs"),
        "already_indexed_files": saved.get("session_touched_files"),
        "latest_vault_pointer": saved.get("latest_vault_pointer"),
        "directive": (
            "Working tree matches handoff signature 100%. Continue directly from `tasks.in_progress` and `tasks.next_steps` without re-reading unchanged files."
            if tree_intact else
            f"WARNING: Files {drifted_since_handoff} were modified outside the agent session after handoff. Inspect only those delta files before continuing."
        )
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Token Economy Governor — Topology & Compression Engine")
    parser.add_argument("--root", type=str, default=".", help="Repository root directory")
    parser.add_argument("--build", action="store_true", help="Force full rebuild of the topology matrix")
    parser.add_argument("--sync", action="store_true", help="Incrementally patch topology after repo modifications/expansions")
    parser.add_argument("--ensure", action="store_true", help="Verify tree signature and incrementally sync if changed")
    parser.add_argument("--query", type=str, help="Extract an N-depth neighborhood subgraph for a file, symbol, or keyword")
    parser.add_argument("--depth", type=int, default=1, help="Connection traversal depth for --query")
    parser.add_argument("--exec-digest", type=str, help="Run command, archive raw log in recovery-vault, return compact digest")
    parser.add_argument("--restore", type=str, help="Restore raw lines from recovery-vault by vault_key")
    parser.add_argument("--span", type=str, help="Line range (e.g. 1-100) for --restore")
    parser.add_argument("--shrink-doc", type=str, help="Compact a Markdown instruction/memory file with recovery-vault backup")
    parser.add_argument("--profile", type=str, help="Get or set output syntax profile (standard|streamlined|telegraphic|atomic|symbolic|status)")
    parser.add_argument("--bind-hooks", action="store_true", help="Bind Git hooks for automatic topology synchronization")
    parser.add_argument("--codeledger-sync", action="store_true", help="Synchronize all git-modified and touched files into .agent/codeledger.json with AST symbol line maps")
    parser.add_argument("--inspect-ledger", type=str, metavar="FILE", help="Inspect a file's CodeLedger entry and symbol line map before reading it whole")
    parser.add_argument("--read-symbol", type=str, metavar="FILE:SYMBOL", help="Extract only a specific function, class, or Lstart-Lend range from a file")
    parser.add_argument("--record-touch", type=str, help="Record read/modified file touch in .agent/codeledger.json")
    parser.add_argument("--note", type=str, default="", help="1-line summary note for --record-touch")
    parser.add_argument("--action", choices=["read", "modified"], default="modified", help="Touch type for --record-touch")
    parser.add_argument("--session-ledger", action="store_true", help="Inspect .agent/codeledger.json freshness")
    parser.add_argument("--list-scripts", action="store_true", help="List all verified reusable auto-scripts in .agent/auto-scripts-registry.json")
    parser.add_argument("--register-script", type=str, metavar="SCRIPT_PATH", help="Audit and register a script into .agent/auto-scripts/ via Signed Quarantine Gate")
    parser.add_argument("--desc", type=str, default="", help="Description for --register-script")
    parser.add_argument("--delegate-script", type=str, metavar="SCRIPT_NAME", help="Execute a quarantined script in .agent/auto-scripts/ and return only clean output")
    parser.add_argument("--script-args", type=str, default="", help="CLI arguments to pass to --delegate-script")
    parser.add_argument("--allow-net", action="store_true", help="Explicitly allow network egress for an auto-script")
    parser.add_argument("--turn-summary", action="store_true", help="Emit ultra-compact git diff summary for unslop turn closure")
    parser.add_argument("--handoff", action="store_true", help="Compile <300-token .agent/HANDOFF.md and .agent/handoff-state.json")
    parser.add_argument("--goal", type=str, default="", help="High-level objective for --handoff")
    parser.add_argument("--completed", type=str, default="", help="Comma-separated completed steps for --handoff")
    parser.add_argument("--in-progress", type=str, default="", help="Current active step for --handoff")
    parser.add_argument("--next", type=str, default="", help="Comma-separated next steps for --handoff")
    parser.add_argument("--resume", action="store_true", help="Verify tree_sig and bootstrap from .agent/handoff-state.json")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Root directory not found: {root}"}), file=sys.stderr)
        return 1

    if args.bind_hooks:
        print(json.dumps(bind_git_hooks(root, Path(__file__).resolve()), indent=2))
        return 0

    if args.profile:
        print(json.dumps(configure_syntax_profile(root, args.profile), indent=2))
        return 0

    if args.handoff:
        print(json.dumps(
            compile_session_handoff(
                root,
                goal=args.goal,
                completed=args.completed,
                in_progress=args.in_progress,
                next_steps=args.next
            ),
            indent=2
        ))
        return 0

    if args.resume:
        print(json.dumps(resume_from_handoff(root), indent=2))
        return 0

    if args.codeledger_sync:
        print(json.dumps(sync_codeledger_from_git(root), indent=2))
        return 0

    if args.inspect_ledger:
        res = inspect_codeledger_file(root, args.inspect_ledger)
        print(json.dumps(res, indent=2))
        return 1 if res.get("status") == "error" else 0

    if args.read_symbol:
        res = read_surgical_symbol_slice(root, args.read_symbol)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "surgical_slice_extracted" else 1

    if args.record_touch:
        res = record_session_touch(root, args.record_touch, note=args.note, action=args.action)
        print(json.dumps(res, indent=2))
        return 1 if "error" in res else 0

    if args.session_ledger:
        res = read_session_ledger(root)
        print(json.dumps(res, indent=2))
        return 1 if "error" in res else 0

    if args.list_scripts:
        print(json.dumps(list_auto_scripts(root), indent=2))
        return 0

    if args.register_script:
        res = register_auto_script(root, args.register_script, description=args.desc, allow_net=args.allow_net)
        print(json.dumps(res, indent=2))
        return 0 if res.get("quarantine_gate") == "VERIFIED" else 1

    if args.delegate_script:
        payload, code = execute_delegated_script(
            root,
            args.delegate_script,
            script_args_str=args.script_args,
            allow_net=args.allow_net
        )
        print(json.dumps(payload, indent=2))
        return code

    if args.turn_summary:
        print(json.dumps(generate_turn_summary(root), indent=2))
        return 0

    if args.exec_digest:
        print(json.dumps(execute_and_digest_command(root, args.exec_digest), indent=2))
        return 0

    if args.restore:
        print(json.dumps(restore_from_vault(root, args.restore, args.span), indent=2))
        return 0

    if args.shrink_doc:
        print(json.dumps(shrink_instruction_document(root, args.shrink_doc), indent=2))
        return 0

    agent_dir = root / ".agent"
    json_path = agent_dir / "topology-index.json"
    md_path = agent_dir / "TOPOLOGY_MATRIX.md"

    previous_index: Optional[Dict[str, Any]] = None
    if json_path.exists():
        try:
            previous_index = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception:
            previous_index = None

    current_sig = compute_tree_signature(root, scan_repository_files(root))
    tree_changed = (
        previous_index is None
        or not md_path.exists()
        or previous_index.get("tree_sig") != current_sig
    )

    delta_report = {
        "added_files": [],
        "modified_files": [],
        "removed_files": [],
        "unchanged_count": previous_index.get("total_files", 0) if previous_index else 0,
        "broken_links": [],
        "has_delta": False
    }

    if args.build or args.sync or (args.ensure and tree_changed) or previous_index is None:
        agent_dir.mkdir(parents=True, exist_ok=True)
        topology_index, delta_report = patch_topology_incrementally(
            root,
            previous_index=previous_index,
            force_full=args.build
        )
        json_path.write_text(json.dumps(topology_index, indent=2), encoding="utf-8")
        md_path.write_text(render_dense_structural_matrix(topology_index), encoding="utf-8")
    else:
        topology_index = previous_index

    if args.query:
        result = extract_neighborhood_subgraph(topology_index, args.query, max(1, args.depth))
        print(json.dumps(result, indent=2))
        return 0

    print(json.dumps({
        "status": "ready",
        "tree_changed": tree_changed,
        "tree_sig": topology_index["tree_sig"],
        "total_files": topology_index["total_files"],
        "delta": delta_report,
        "matrix_path": str(md_path.relative_to(root)),
        "index_path": str(json_path.relative_to(root))
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
