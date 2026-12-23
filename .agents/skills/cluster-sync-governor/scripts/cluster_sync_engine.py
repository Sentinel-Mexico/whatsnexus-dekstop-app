#!/usr/bin/env python3
"""
Deterministic Cluster Sync Governor Engine (v1.1.0).
Subsystems:
1. Per-skill version reconciliation across skills/*/SKILL.md, check_update.py, and catalog.json (--reconcile-catalog [--auto-fix])
2. Bilingual documentation parity & broken link verification across root/skills/per-skill READMEs (--verify-bilingual-docs)
3. Semantic trigger-collision Jaccard auditor across all skill descriptions (--audit-triggers)
4. Cluster parity status reporter (--status)

Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

STOP_WORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "before", "between", "by", "can",
    "for", "from", "in", "into", "is", "it", "of", "on", "or", "per", "that",
    "the", "to", "use", "via", "when", "with", "without", "all", "any", "only",
    "de", "del", "el", "en", "la", "las", "lo", "los", "o", "para", "por",
    "que", "se", "sin", "su", "sus", "un", "una", "unos", "y",
    "deterministic", "determinista", "governor", "gobernador", "skill", "skills",
    "sentinel", "mexico", "universal", "workflow", "workflows", "project", "projects",
    "repository", "repositories", "agent", "agents", "enforces", "supports", "reads",
    "reading", "using", "across", "always", "never", "strict", "root", "file", "files",
    "json", "md", "v1", "v2", "v3", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    "10", "100", "21", "51", "16", "17", "18", "19", "60fps",
}


def parse_skill_frontmatter(skill_md: Path) -> Dict[str, Any]:
    """Extracts name, description, license, and metadata.version from a SKILL.md YAML block."""
    raw = skill_md.read_text(encoding="utf-8", errors="replace")
    if not raw.startswith("---"):
        return {"error": "Missing YAML frontmatter"}
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {"error": "Malformed YAML frontmatter"}
    fm = parts[1]

    def extract_field(pattern: str) -> str:
        m = re.search(pattern, fm, re.MULTILINE)
        return m.group(1).strip().strip("'\"") if m else ""

    name = extract_field(r"^name:\s*(.+)$")
    desc = extract_field(r"^description:\s*(.+)$")
    lic = extract_field(r"^license:\s*(.+)$")
    ver = extract_field(r"^\s+version:\s*(.+)$")
    if not ver:
        ver = extract_field(r"^version:\s*(.+)$")

    return {
        "name": name or skill_md.parent.name,
        "version": ver,
        "description": desc,
        "license": lic,
    }


def discover_skills(root: Path) -> List[Dict[str, Any]]:
    skills_dir = root / "skills"
    results: List[Dict[str, Any]] = []
    if not skills_dir.is_dir():
        return results
    for entry in sorted(skills_dir.iterdir(), key=lambda p: p.name):
        skill_md = entry / "SKILL.md"
        if entry.is_dir() and skill_md.is_file():
            meta = parse_skill_frontmatter(skill_md)
            meta["dir_name"] = entry.name
            meta["skill_md_path"] = skill_md
            meta["check_update_path"] = entry / "scripts" / "check_update.py"
            results.append(meta)
    return results


def inspect_or_fix_check_update(check_path: Path, expected_ver: str, auto_fix: bool) -> Dict[str, Any]:
    if not check_path.is_file():
        return {"status": "missing_script", "version": None}

    content = check_path.read_text(encoding="utf-8", errors="replace")
    ver_rx = re.compile(r'^((?:LOCAL_VERSION|CURRENT_VERSION|SKILL_VERSION)\s*=\s*["\'])([^"\']+)(["\'])', re.MULTILINE)
    m = ver_rx.search(content)
    if not m:
        return {"status": "dynamic_skill_md", "version": expected_ver}

    current_ver = m.group(2).strip()
    if current_ver == expected_ver:
        return {"status": "synced", "version": current_ver}

    if auto_fix:
        updated = ver_rx.sub(rf"\g<1>{expected_ver}\g<3>", content, count=1)
        check_path.write_text(updated, encoding="utf-8")
        return {"status": "fixed", "previous_version": current_ver, "version": expected_ver}

    return {"status": "drift", "found_version": current_ver, "expected_version": expected_ver}


def reconcile_catalog(root: Path, auto_fix: bool = False) -> Tuple[int, Dict[str, Any]]:
    discovered = discover_skills(root)
    catalog_path = root / "catalog.json"
    if not catalog_path.is_file():
        return 1, {"status": "error", "message": "catalog.json not found in repository root."}

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    cat_skills = catalog.get("skills", [])
    cat_by_id = {item.get("id"): item for item in cat_skills if isinstance(item, dict)}

    drift_items: List[Dict[str, Any]] = []
    fixed_items: List[Dict[str, Any]] = []
    inventory: List[Dict[str, Any]] = []
    catalog_dirty = False

    for sk in discovered:
        sid = sk["dir_name"]
        auth_ver = sk.get("version") or "1.0.0"

        cu_res = inspect_or_fix_check_update(sk["check_update_path"], auth_ver, auto_fix=auto_fix)
        if cu_res["status"] == "drift":
            drift_items.append({
                "skill": sid,
                "target": f"skills/{sid}/scripts/check_update.py",
                "found": cu_res["found_version"],
                "expected": auth_ver,
            })
        elif cu_res["status"] == "fixed":
            fixed_items.append({
                "skill": sid,
                "target": f"skills/{sid}/scripts/check_update.py",
                "previous": cu_res["previous_version"],
                "new": auth_ver,
            })

        cat_entry = cat_by_id.get(sid)
        if not cat_entry:
            drift_items.append({
                "skill": sid,
                "target": "catalog.json",
                "found": "missing_entry",
                "expected": auth_ver,
            })
            cat_state = "missing"
        elif cat_entry.get("version") != auth_ver:
            old_v = cat_entry.get("version")
            if auto_fix:
                cat_entry["version"] = auth_ver
                catalog_dirty = True
                fixed_items.append({
                    "skill": sid,
                    "target": "catalog.json",
                    "previous": old_v,
                    "new": auth_ver,
                })
                cat_state = "fixed"
            else:
                drift_items.append({
                    "skill": sid,
                    "target": "catalog.json",
                    "found": old_v,
                    "expected": auth_ver,
                })
                cat_state = "drift"
        else:
            cat_state = "synced"

        inventory.append({
            "id": sid,
            "skill_md_version": auth_ver,
            "check_update_status": cu_res["status"],
            "catalog_status": cat_state,
        })

    if auto_fix and catalog_dirty:
        catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Detect orphaned catalog entries whose directory no longer exists
    discovered_ids = {sk["dir_name"] for sk in discovered}
    orphan_entries = [cid for cid in sorted(cat_by_id) if cid not in discovered_ids]
    for orphan in orphan_entries:
        drift_items.append({
            "skill": orphan,
            "target": "catalog.json",
            "found": "orphan_entry",
            "expected": "removed_or_created",
        })

    if drift_items:
        status = "drift_detected"
        code = 1
    elif fixed_items:
        status = "reconciled"
        code = 0
    else:
        status = "synced"
        code = 0

    return code, {
        "status": status,
        "skills_count": len(discovered),
        "catalog_count": len(cat_skills),
        "auto_fix": auto_fix,
        "drift_count": len(drift_items),
        "fixed_count": len(fixed_items),
        "drift_items": drift_items,
        "fixed_items": fixed_items,
        "inventory": inventory,
    }


def _tokenize_description(desc: str) -> Set[str]:
    tokens = set(re.findall(r"[a-z0-9]+", desc.lower()))
    return {t for t in tokens if len(t) >= 3 and t not in STOP_WORDS}


def audit_trigger_collisions(root: Path, threshold: float = 0.45) -> Tuple[int, Dict[str, Any]]:
    discovered = discover_skills(root)
    collisions: List[Dict[str, Any]] = []
    metadata_errors: List[Dict[str, Any]] = []
    pair_scores: List[Dict[str, Any]] = []

    token_map: Dict[str, Set[str]] = {}
    for sk in discovered:
        sid = sk["dir_name"]
        desc = sk.get("description", "")
        if not desc:
            metadata_errors.append({"skill": sid, "error": "Missing description"})
        elif len(desc) > 1024:
            metadata_errors.append({"skill": sid, "error": f"Description length {len(desc)} > 1024"})
        token_map[sid] = _tokenize_description(desc)

    max_sim = 0.0
    for a, b in itertools.combinations(sorted(token_map.keys()), 2):
        ta, tb = token_map[a], token_map[b]
        union = ta | tb
        inter = ta & tb
        sim = round(len(inter) / len(union), 4) if union else 0.0
        if sim > max_sim:
            max_sim = sim
        entry = {
            "pair": [a, b],
            "jaccard": sim,
            "shared_terms": sorted(list(inter))[:8],
        }
        pair_scores.append(entry)
        if sim >= threshold:
            collisions.append(entry)

    pair_scores.sort(key=lambda x: x["jaccard"], reverse=True)
    ok = (len(collisions) == 0 and len(metadata_errors) == 0)
    return (0 if ok else 1), {
        "status": "PASSED" if ok else "COLLISION_DETECTED",
        "skills_audited": len(discovered),
        "threshold": threshold,
        "max_similarity": max_sim,
        "collisions_count": len(collisions),
        "collisions": collisions,
        "metadata_errors": metadata_errors,
        "top_pairs": pair_scores[:5],
    }


_TABLE_ROW_RX = re.compile(
    r"^\|\s*\[`([a-z0-9-]+)`\]\(([^)]+)\)[^|]*\|\s*`[^`]+`\s*\|\s*`([0-9]+\.[0-9]+\.[0-9]+[^`\s]*)`\s*\|",
    re.MULTILINE,
)
_BADGE_VER_RX = re.compile(r"img\.shields\.io/badge/version-([0-9]+\.[0-9]+\.[0-9]+)-")
SUPPORTED_DOC_LANGS: List[Tuple[str, str]] = [
    ("en", "README.md"),
    ("es", "README.es.md"),
    ("fr", "README.fr.md"),
    ("ru", "README.ru.md"),
    ("zh", "README.zh.md"),
]
REQUIRED_SWITCHER_TOKENS: Tuple[str, ...] = (
    "[English](README.md)",
    "[Español](README.es.md)",
    "[Français](README.fr.md)",
    "[Русский](README.ru.md)",
    "[中文](README.zh.md)",
)


def _check_switcher_bar(text: str, rel_doc: str, errors: List[Dict[str, Any]], skill_id: str | None = None) -> None:
    missing = [tok for tok in REQUIRED_SWITCHER_TOKENS if tok not in text]
    if missing:
        entry: Dict[str, Any] = {
            "file": rel_doc,
            "error": f"Incomplete 5-language switcher bar (missing: {', '.join(missing)})",
        }
        if skill_id:
            entry["skill"] = skill_id
        errors.append(entry)


def verify_bilingual_docs(root: Path) -> Tuple[int, Dict[str, Any]]:
    """Audits 5-language (EN/ES/FR/RU/ZH) README parity, badges, tables, and localized internal links."""
    discovered = discover_skills(root)
    expected_versions: Dict[str, str] = {
        sk["dir_name"]: (sk.get("version") or "1.0.0") for sk in discovered
    }
    catalog_path = root / "catalog.json"
    cluster_version = ""
    if catalog_path.is_file():
        try:
            cat_data = json.loads(catalog_path.read_text(encoding="utf-8"))
            cluster_version = str((cat_data.get("cluster") or {}).get("version") or "").strip()
        except Exception:
            pass

    errors: List[Dict[str, Any]] = []
    checked_files: List[str] = []

    root_files = {fname for _, fname in SUPPORTED_DOC_LANGS}
    index_specs: List[Tuple[str, str, str]] = []
    for lang, fname in SUPPORTED_DOC_LANGS:
        index_specs.append((fname, lang, fname))
        index_specs.append((f"skills/{fname}", lang, fname))

    for rel_path, lang, doc_fname in index_specs:
        fpath = root / rel_path
        if not fpath.is_file():
            errors.append({"file": rel_path, "error": "Missing required documentation file"})
            continue
        checked_files.append(rel_path)
        text = fpath.read_text(encoding="utf-8", errors="replace")
        _check_switcher_bar(text, rel_path, errors)

        if rel_path in root_files and cluster_version:
            bm = _BADGE_VER_RX.search(text)
            if not bm:
                errors.append({"file": rel_path, "error": "Missing cluster version badge"})
            elif bm.group(1) != cluster_version:
                errors.append({
                    "file": rel_path,
                    "error": f"Cluster badge version '{bm.group(1)}' != catalog cluster.version '{cluster_version}'",
                })

        if lang != "en":
            localized_skills_index = f"skills/{doc_fname}"
            localized_root_doc = f"../{doc_fname}"
            if rel_path == doc_fname:
                for ln in text.splitlines():
                    if re.search(r"\]\(skills/README\.md\)", ln) and localized_skills_index not in ln:
                        errors.append({
                            "file": rel_path,
                            "error": f"Broken localized link: references 'skills/README.md' instead of '{localized_skills_index}'",
                        })
                        break
            elif rel_path == localized_skills_index:
                for ln in text.splitlines():
                    if re.search(r"\]\(\.\./README\.md\)", ln) and localized_root_doc not in ln:
                        errors.append({
                            "file": rel_path,
                            "error": f"Broken localized link: references '../README.md' instead of '{localized_root_doc}'",
                        })
                        break

        found_rows: Dict[str, Tuple[str, str]] = {}
        for sid, link_target, row_ver in _TABLE_ROW_RX.findall(text):
            found_rows[sid] = (link_target, row_ver)
            if sid not in expected_versions:
                errors.append({"file": rel_path, "skill": sid, "error": "Orphan skill row in documentation table"})
                continue
            if row_ver != expected_versions[sid]:
                errors.append({
                    "file": rel_path,
                    "skill": sid,
                    "error": f"Version mismatch in table: found '{row_ver}', expected '{expected_versions[sid]}'",
                })
            if not link_target.endswith(doc_fname):
                errors.append({
                    "file": rel_path,
                    "skill": sid,
                    "error": f"Language link mismatch: '{link_target}' should target '{doc_fname}'",
                })

        for sid in sorted(expected_versions):
            if sid not in found_rows:
                errors.append({"file": rel_path, "skill": sid, "error": "Missing skill row in documentation table"})

    for sk in discovered:
        sid = sk["dir_name"]
        auth_ver = expected_versions[sid]
        for lang, fname in SUPPORTED_DOC_LANGS:
            rel_doc = f"skills/{sid}/{fname}"
            doc_path = root / rel_doc
            if not doc_path.is_file():
                errors.append({"file": rel_doc, "skill": sid, "error": f"Missing {lang} skill README"})
                continue
            checked_files.append(rel_doc)
            doc_text = doc_path.read_text(encoding="utf-8", errors="replace")
            bm = _BADGE_VER_RX.search(doc_text)
            if not bm:
                errors.append({"file": rel_doc, "skill": sid, "error": "Missing skill version badge"})
            elif bm.group(1) != auth_ver:
                errors.append({
                    "file": rel_doc,
                    "skill": sid,
                    "error": f"Skill badge version '{bm.group(1)}' != SKILL.md '{auth_ver}'",
                })
            _check_switcher_bar(doc_text, rel_doc, errors, skill_id=sid)

    ok = len(errors) == 0
    return (0 if ok else 1), {
        "status": "PASSED" if ok else "MULTILINGUAL_DOC_DRIFT",
        "languages": [lang for lang, _ in SUPPORTED_DOC_LANGS],
        "cluster_version": cluster_version,
        "skills_audited": len(discovered),
        "docs_checked": len(checked_files),
        "errors_count": len(errors),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Cluster Sync Governor v1.1.0")
    parser.add_argument("--root", type=str, default=".", help="Cluster repository root")
    parser.add_argument("--reconcile-catalog", action="store_true", help="Verify/sync versions across SKILL.md, check_update.py, and catalog.json")
    parser.add_argument("--auto-fix", action="store_true", help="Write synchronized versions into check_update.py and catalog.json")
    parser.add_argument("--verify-bilingual-docs", action="store_true", help="Verify EN/ES README table parity, badge versions, and bilingual links")
    parser.add_argument("--audit-triggers", action="store_true", help="Audit SKILL.md descriptions for semantic trigger collisions")
    parser.add_argument("--threshold", type=float, default=0.45, help="Jaccard collision threshold (default: 0.45)")
    parser.add_argument("--status", action="store_true", help="Print cluster inventory & parity status summary")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(json.dumps({"status": "error", "message": f"Root not found: {root}"}), file=sys.stderr)
        return 1

    if args.reconcile_catalog:
        code, payload = reconcile_catalog(root, auto_fix=args.auto_fix)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    if args.verify_bilingual_docs:
        code, payload = verify_bilingual_docs(root)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    if args.audit_triggers:
        code, payload = audit_trigger_collisions(root, threshold=args.threshold)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return code

    if args.status:
        code, rec = reconcile_catalog(root, auto_fix=False)
        print(json.dumps({
            "status": rec["status"],
            "skills_count": rec["skills_count"],
            "catalog_count": rec["catalog_count"],
            "drift_count": rec["drift_count"],
            "drift_items": rec["drift_items"],
        }, indent=2, ensure_ascii=False))
        return code

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
