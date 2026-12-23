#!/usr/bin/env python3
"""
Deterministic Universal Version Synchronizer (v2.0.0) for Sentinel Mexico.
Subsystems:
1. Dual-Version Ground Truth Resolver (reads base_version & new_version from .agent/semver-ledger.json + polyglot manifests)
2. Agnostic UTF-8 Text Scanner with Binary/Size Filter & Historical File Shield (protects changelogs & lockfiles)
3. Contextual Regex Engine (plaintext version.txt/VERSION, JSON/TOML/YAML manifests, code constants, UI footers/badges, README headers)
4. Persistent Manifest Cache (assets/version-manifest.json)
5. Drift Auditor (--verify) & Atomic Rollback (--rollback)
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

IGNORED_DIRS: Set[str] = {
    "node_modules", ".git", "dist", "build", "out", "coverage",
    ".next", ".turbo", ".nuxt", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".venv", "venv", "env", "target", "vendor",
    ".agent", ".agents", ".claude", ".cursor", ".idea", ".vscode"
}

PROTECTED_FILES: Set[str] = {
    "changelog.md", "changelog-dev.md", "CHANGELOG.md", "CHANGELOG-dev.md", "HISTORY.md",
    "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.lock",
    "poetry.lock", "uv.lock", "composer.lock", "Gemfile.lock",
    "version-manifest.json", ".update_cache.json", "semver-ledger.json"
}

DEDICATED_VERSION_FILENAMES: Set[str] = {
    "version.txt", "VERSION", ".version", "release.txt", "VERSION.txt"
}

MANIFEST_PRIORITY: List[str] = [
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "pubspec.yaml",
    "composer.json",
    "version.txt",
    "VERSION",
]

SEMVER_PATTERN = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?"
MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB


def get_manifest_cache_path() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "version-manifest.json"


def load_semver_ledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "semver-ledger.json"
    if ledger_path.exists():
        try:
            return json.loads(ledger_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"active_cycle": None, "history": []}


def read_polyglot_ground_truth(root: Path) -> Tuple[str, Optional[str], str]:
    """
    Returns (target_new_version, previous_base_version, source_description).
    Prioritizes .agent/semver-ledger.json so we know BOTH the old version to search for
    and the new version to propagate.
    """
    ledger = load_semver_ledger(root)
    active = ledger.get("active_cycle")
    if active and active.get("new_version"):
        return (
            str(active["new_version"]).strip(),
            str(active.get("base_version", "")).strip() or None,
            ".agent/semver-ledger.json"
        )

    last_base: Optional[str] = None
    history = ledger.get("history", [])
    if history and isinstance(history[-1], dict):
        last_base = history[-1].get("base_version")

    for name in MANIFEST_PRIORITY:
        candidate = root / name
        if not candidate.exists() or not candidate.is_file():
            continue
        content = candidate.read_text(encoding="utf-8", errors="replace")
        if name in ("package.json", "composer.json"):
            try:
                v = json.loads(content).get("version")
                if v:
                    return str(v).strip(), last_base, name
            except Exception:
                pass
        elif name in ("pyproject.toml", "Cargo.toml"):
            m = re.search(r'^\s*version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
            if m:
                return m.group(1).strip(), last_base, name
        elif name == "pubspec.yaml":
            m = re.search(r'^\s*version\s*:\s*["\']?([^"\'\s+#]+)', content, re.MULTILINE)
            if m:
                return m.group(1).strip(), last_base, name
        elif name in ("version.txt", "VERSION"):
            for line in content.splitlines():
                cleaned = line.strip().lstrip("vV")
                if re.match(rf"^{SEMVER_PATTERN}$", cleaned):
                    return cleaned, last_base, name

    if history:
        for item in reversed(history):
            if isinstance(item, dict) and (item.get("new_version") or item.get("restored_version")):
                return str(item.get("new_version") or item.get("restored_version")).strip(), last_base, ".agent/semver-ledger.json"

    return "1.0.0", last_base, "default"


def is_text_file(fpath: Path) -> bool:
    try:
        st = fpath.stat()
        if st.st_size == 0 or st.st_size > MAX_FILE_SIZE_BYTES:
            return False
        with fpath.open("rb") as f:
            chunk = f.read(1024)
            if b"\x00" in chunk:
                return False
        return True
    except Exception:
        return False


def should_skip_file(root: Path, fpath: Path, include_skills: bool = False) -> bool:
    if fpath.name in PROTECTED_FILES:
        return True
    rel = fpath.relative_to(root).as_posix()
    if not include_skills and rel.startswith("skills/"):
        return True
    if rel.startswith("templates/"):
        return True
    return False


def build_contextual_patterns(version_token: Optional[str] = None) -> List[Tuple[str, re.Pattern]]:
    """
    Builds contextual regex patterns matching application version declarations across:
    - Plaintext version files (version.txt, VERSION)
    - JSON/TOML/YAML manifests
    - Code constants (VERSION = "...", APP_VERSION = "...", appVersion: "...")
    - Frontend UI components (<span>v1.2.3</span>, Version: 1.2.3, App v1.2.3)
    - Markdown badges & headings (img.shields.io/badge/version-1.2.3, # Title v1.2.3)
    """
    ver_pat = re.escape(version_token) if version_token else SEMVER_PATTERN

    return [
        (
            "json_version",
            re.compile(rf'("version"\s*:\s*")({ver_pat})(")')
        ),
        (
            "toml_yaml_version",
            re.compile(rf'^(\s*(?:version|app_version)\s*[:=]\s*["\']?)({ver_pat})(["\']?\s*)$', re.MULTILINE)
        ),
        (
            "xml_version",
            re.compile(rf'(<version>\s*v?)({ver_pat})(\s*</version>)', re.IGNORECASE)
        ),
        (
            "code_constant",
            re.compile(
                rf'(\b(?:APP_VERSION|PROJECT_VERSION|CURRENT_VERSION|RELEASE_VERSION|VERSION|appVersion|projectVersion)\b\s*(?::\s*string\s*)?[:=]\s*["\']v?)({ver_pat})(["\'])'
            )
        ),
        (
            "shield_badge",
            re.compile(rf'(shields\.io/badge/(?:version|release)-v?)({ver_pat})(-[a-zA-Z0-9]+)')
        ),
        (
            "markdown_header_or_meta",
            re.compile(
                rf'(^(?:#+\s+[^\n]*?\bv|\*\*Version:?\*\*\s*`?v?|version[:\s]+`?v?))({ver_pat})(`?)',
                re.IGNORECASE | re.MULTILINE
            )
        ),
        (
            "frontend_ui_tag",
            re.compile(
                rf'(>\s*(?:Version:?|Versión:?|App|Release)?\s*v)({ver_pat})(\s*<)',
                re.IGNORECASE
            )
        ),
    ]


def inspect_file_for_version(
    root: Path,
    fpath: Path,
    target_version: str,
    base_version: Optional[str]
) -> Optional[Dict[str, Any]]:
    rel_path = fpath.relative_to(root).as_posix()
    try:
        content = fpath.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None

    matched_categories: List[str] = []
    detected_values: Set[str] = set()

    if fpath.name in DEDICATED_VERSION_FILENAMES:
        m = re.search(rf"\b({SEMVER_PATTERN})\b", content)
        if m:
            matched_categories.append("dedicated_plaintext")
            detected_values.add(m.group(1))

    for cat_name, regex in build_contextual_patterns(None):
        for m in regex.finditer(content):
            groups = m.groups()
            ver_val = groups[1] if len(groups) >= 2 else groups[0]
            if ver_val in (target_version, base_version) or fpath.name in MANIFEST_PRIORITY:
                matched_categories.append(cat_name)
                detected_values.add(ver_val)

    if not matched_categories:
        for candidate_v in filter(None, [base_version, target_version]):
            if re.search(rf"\bv?{re.escape(candidate_v)}\b", content):
                if re.search(
                    rf"(?:version|versión|release|app|v{re.escape(candidate_v)})",
                    content,
                    re.IGNORECASE
                ):
                    matched_categories.append("exact_version_token")
                    detected_values.add(candidate_v)

    if not matched_categories:
        return None

    return {
        "path": rel_path,
        "categories": sorted(list(set(matched_categories))),
        "detected_versions": sorted(list(detected_values)),
        "in_sync": (list(detected_values) == [target_version])
    }


def discover_version_occurrences(
    root: Path,
    include_skills: bool = False
) -> Dict[str, Any]:
    target_version, base_version, source_gt = read_polyglot_ground_truth(root)
    manifest_path = get_manifest_cache_path()

    previously_tracked: Set[str] = set()
    if manifest_path.exists():
        try:
            old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for item in old_manifest.get("tracked_files", []):
                if isinstance(item, str):
                    previously_tracked.add(item)
                elif isinstance(item, dict) and "path" in item:
                    previously_tracked.add(item["path"])
        except Exception:
            pass

    discovered_entries: Dict[str, Dict[str, Any]] = {}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in IGNORED_DIRS and not d.startswith(".tmp")
        ]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if should_skip_file(root, fpath, include_skills=include_skills):
                continue
            if not is_text_file(fpath):
                continue

            info = inspect_file_for_version(root, fpath, target_version, base_version)
            if info:
                discovered_entries[info["path"]] = info

    for rel_prev in sorted(previously_tracked):
        fpath = root / rel_prev
        if rel_prev not in discovered_entries and fpath.exists() and is_text_file(fpath):
            if not should_skip_file(root, fpath, include_skills=include_skills):
                info = inspect_file_for_version(root, fpath, target_version, base_version)
                if info:
                    discovered_entries[rel_prev] = info

    entries_list = [discovered_entries[k] for k in sorted(discovered_entries.keys())]
    payload = {
        "status": "discovered",
        "ground_truth_source": source_gt,
        "target_version": target_version,
        "base_version": base_version,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(entries_list),
        "tracked_files": [e["path"] for e in entries_list],
        "details": entries_list
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def apply_version_replacement_to_file(
    fpath: Path,
    new_version: str,
    old_version: Optional[str]
) -> Tuple[bool, int]:
    """
    Updates a single file atomically to `new_version`.
    Returns (was_modified, replacements_count).
    """
    content = fpath.read_text(encoding="utf-8", errors="ignore")
    updated = content
    total_subs = 0

    if fpath.name in DEDICATED_VERSION_FILENAMES:
        updated, n = re.subn(rf"\b{SEMVER_PATTERN}\b", new_version, updated, count=1)
        if n > 0 and updated != content:
            fpath.write_text(updated, encoding="utf-8")
            return True, n
        return False, 0

    if fpath.suffix.lower() == ".json":
        try:
            data = json.loads(content)
            if isinstance(data, dict) and "version" in data and data["version"] != new_version:
                data["version"] = new_version
                fpath.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                return True, 1
        except Exception:
            pass

    token_to_replace = old_version if old_version else None
    patterns = build_contextual_patterns(token_to_replace)

    for cat_name, regex in patterns:
        if cat_name == "markdown_header_or_meta":
            updated, n = regex.subn(rf"\g<1>{new_version}\g<3>", updated)
        else:
            updated, n = regex.subn(rf"\g<1>{new_version}\g<3>", updated)
        total_subs += n

    if old_version and old_version != new_version and old_version in updated:
        updated, n = re.subn(
            rf"(?<![0-9.])(v?){re.escape(old_version)}(?![0-9.])",
            rf"\g<1>{new_version}",
            updated
        )
        total_subs += n

    if updated != content:
        fpath.write_text(updated, encoding="utf-8")
        return True, max(1, total_subs)

    return False, 0


def sync_all_versions(
    root: Path,
    explicit_target: Optional[str] = None,
    explicit_old: Optional[str] = None,
    include_skills: bool = False
) -> Dict[str, Any]:
    gt_target, gt_base, source_gt = read_polyglot_ground_truth(root)
    target_version = explicit_target or gt_target
    old_version = explicit_old or gt_base

    discovery = discover_version_occurrences(root, include_skills=include_skills)
    tracked_paths: List[str] = discovery["tracked_files"]

    updated_files: List[str] = []
    total_replacements = 0

    for rel_path in tracked_paths:
        fpath = root / rel_path
        if not fpath.exists():
            continue
        modified, count = apply_version_replacement_to_file(
            fpath,
            new_version=target_version,
            old_version=old_version
        )
        if modified:
            updated_files.append(rel_path)
            total_replacements += count

    post_discovery = discover_version_occurrences(root, include_skills=include_skills)

    return {
        "status": "synced",
        "ground_truth_source": source_gt,
        "previous_version": old_version,
        "target_version": target_version,
        "files_tracked": len(post_discovery["tracked_files"]),
        "files_updated": len(updated_files),
        "total_replacements": total_replacements,
        "updated_paths": updated_files
    }


def verify_version_parity(root: Path, include_skills: bool = False) -> Dict[str, Any]:
    discovery = discover_version_occurrences(root, include_skills=include_skills)
    target_version = discovery["target_version"]
    drifted = [
        item for item in discovery["details"]
        if not item["in_sync"]
    ]
    return {
        "status": "clean" if not drifted else "drift_detected",
        "target_version": target_version,
        "ground_truth_source": discovery["ground_truth_source"],
        "files_checked": discovery["count"],
        "drifted_count": len(drifted),
        "drifted_files": drifted
    }


def rollback_synced_versions(root: Path, include_skills: bool = False) -> Dict[str, Any]:
    target_version, base_version, _ = read_polyglot_ground_truth(root)
    if not base_version or base_version == target_version:
        return {
            "status": "error",
            "code": "NO_BASE_VERSION",
            "message": "No previous base_version found in .agent/semver-ledger.json to roll back to."
        }

    res = sync_all_versions(
        root,
        explicit_target=base_version,
        explicit_old=target_version,
        include_skills=include_skills
    )
    res["status"] = "rolled_back"
    res["restored_version"] = base_version
    return res


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Universal Version Synchronizer v2.0.0")
    parser.add_argument("--root", type=str, default=".", help="Repository root path")
    parser.add_argument("--discover", action="store_true", help="Scan repo and build assets/version-manifest.json")
    parser.add_argument("--sync", action="store_true", help="Synchronize all tracked files to authoritative version")
    parser.add_argument("--verify", action="store_true", help="Audit tracked files for version drift without modifying them")
    parser.add_argument("--rollback", action="store_true", help="Revert tracked files back to base_version from semver-ledger")
    parser.add_argument("--from-version", type=str, default=None, help="Explicit old version string to replace")
    parser.add_argument("--to-version", type=str, default=None, help="Explicit new target version string")
    parser.add_argument("--include-skills", action="store_true", help="Also synchronize metadata.version inside skills/*/SKILL.md")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.discover:
        res = discover_version_occurrences(root, include_skills=args.include_skills)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.verify:
        res = verify_version_parity(root, include_skills=args.include_skills)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    if args.rollback:
        res = rollback_synced_versions(root, include_skills=args.include_skills)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "rolled_back" else 1

    if args.sync:
        res = sync_all_versions(
            root,
            explicit_target=args.to_version,
            explicit_old=args.from_version,
            include_skills=args.include_skills
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
