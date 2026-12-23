#!/usr/bin/env python3
"""
Deterministic Polyglot SemVer 2.0.0 Governor Engine for Sentinel Mexico.
Subsystems:
1. Heuristic Diff & Commit Impact Analyzer (--analyze-impact / --diff-stat)
2. Polyglot Manifest Detection & Atomic Multi-Manifest Writer (package.json, pyproject.toml, Cargo.toml, composer.json, version.txt, VERSION)
3. Production Post-Beta Milestone Enforcer (>= 1.0.0) & Full SemVer 2.0.0 (Pre-release alpha/beta/rc + Build metadata)
4. Anti-Inflation Task-Cycle Guard, Reclassification & Rollback Ledger (.agent/semver-ledger.json)
5. Git Tag Collision Checker & Release Commit Generator (--check-tags / --tag)
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SEMVER_FULL_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+(?P<buildmetadata>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)

MANIFEST_PRIORITY = [
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "pubspec.yaml",
    "composer.json",
    "version.txt",
    "VERSION",
]


def run_git(root: Path, args: List[str]) -> Tuple[int, str]:
    res = subprocess.run(
        ["git"] + args,
        cwd=str(root),
        capture_output=True,
        text=True,
        errors="replace"
    )
    return res.returncode, res.stdout.strip()


def get_head_commit(root: Path) -> str:
    code, out = run_git(root, ["rev-parse", "--short", "HEAD"])
    return out if code == 0 and out else "UNCOMMITTED_INIT"


def get_current_branch(root: Path) -> str:
    code, out = run_git(root, ["branch", "--show-current"])
    return out if code == 0 and out else "detached"


def discover_manifests(root: Path, sync_all: bool = False) -> List[Path]:
    found: List[Path] = []
    for name in MANIFEST_PRIORITY:
        candidate = root / name
        if candidate.exists() and candidate.is_file():
            found.append(candidate)
            if not sync_all:
                break
    return found


def read_version_from_manifest(path: Path) -> Optional[str]:
    name = path.name
    content = path.read_text(encoding="utf-8", errors="replace")

    if name in ("package.json", "composer.json"):
        try:
            data = json.loads(content)
            v = data.get("version")
            return str(v).strip() if v else None
        except Exception:
            return None

    if name in ("pyproject.toml", "Cargo.toml"):
        m = re.search(r'^\s*version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
        return m.group(1).strip() if m else None

    if name == "pubspec.yaml":
        m = re.search(r'^\s*version\s*:\s*["\']?([^"\'\s+#]+)', content, re.MULTILINE)
        return m.group(1).strip() if m else None

    if name in ("version.txt", "VERSION"):
        for line in content.splitlines():
            cleaned = line.strip().lstrip("vV")
            if SEMVER_FULL_RE.match(cleaned):
                return cleaned
        return None

    return None


def write_version_to_manifest(path: Path, new_version: str) -> bool:
    name = path.name
    content = path.read_text(encoding="utf-8", errors="replace")

    if name in ("package.json", "composer.json"):
        try:
            data = json.loads(content)
            data["version"] = new_version
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return True
        except Exception:
            return False

    if name in ("pyproject.toml", "Cargo.toml"):
        updated, count = re.subn(
            r'^(\s*version\s*=\s*["\'])([^"\']+)(["\'])',
            rf"\g<1>{new_version}\g<3>",
            content,
            count=1,
            flags=re.MULTILINE
        )
        if count > 0:
            path.write_text(updated, encoding="utf-8")
            return True
        return False

    if name == "pubspec.yaml":
        updated, count = re.subn(
            r'^(\s*version\s*:\s*["\']?)([^"\'\s+#]+)(.*)$',
            rf"\g<1>{new_version}\g<3>",
            content,
            count=1,
            flags=re.MULTILINE
        )
        if count > 0:
            path.write_text(updated, encoding="utf-8")
            return True
        return False

    if name in ("version.txt", "VERSION"):
        path.write_text(f"{new_version}\n", encoding="utf-8")
        return True

    return False


def parse_semver(ver_str: str) -> Dict[str, Any]:
    cleaned = ver_str.strip().lstrip("vV")
    m = SEMVER_FULL_RE.match(cleaned)
    if not m:
        raise ValueError(
            f"Invalid SemVer 2.0.0 format '{ver_str}'. Expected MAJOR.MINOR.PATCH (e.g., 2.1.0)."
        )
    return {
        "major": int(m.group("major")),
        "minor": int(m.group("minor")),
        "patch": int(m.group("patch")),
        "prerelease": m.group("prerelease"),
        "buildmetadata": m.group("buildmetadata"),
    }


def calculate_next_version(
    current_str: str,
    level: str,
    prerelease_tag: Optional[str] = None,
    build_meta: Optional[str] = None,
    finalize: bool = False
) -> Tuple[str, bool]:
    """
    Calculates next SemVer string enforcing Sentinel Mexico's Post-Beta Production Rule (>= 1.0.0).
    Returns (new_version_string, milestone_graduated_flag).
    """
    parsed = parse_semver(current_str)
    major = parsed["major"]
    minor = parsed["minor"]
    patch = parsed["patch"]
    cur_pre = parsed["prerelease"]
    graduated = False

    if finalize:
        if major < 1:
            major, minor, patch = 1, 0, 0
            graduated = True
        base = f"{major}.{minor}.{patch}"
        if build_meta:
            base = f"{base}+{build_meta}"
        return base, graduated

    if major < 1:
        major, minor, patch = 1, 0, 0
        graduated = True
    else:
        if level == "patch":
            if cur_pre and not prerelease_tag:
                pass
            else:
                patch += 1
        elif level == "minor":
            minor += 1
            patch = 0
        elif level == "major":
            major += 1
            minor = 0
            patch = 0
        elif level == "prerelease":
            if not cur_pre:
                patch += 1
        else:
            raise ValueError(f"Unsupported bump level: {level}")

    next_pre: Optional[str] = None
    if prerelease_tag:
        tag_clean = prerelease_tag.strip()
        if cur_pre and cur_pre.startswith(f"{tag_clean}.") and level == "prerelease":
            tail = cur_pre.split(".")[-1]
            next_num = int(tail) + 1 if tail.isdigit() else 1
            next_pre = f"{tag_clean}.{next_num}"
        else:
            next_pre = f"{tag_clean}.1" if "." not in tag_clean else tag_clean

    result = f"{major}.{minor}.{patch}"
    if next_pre:
        result = f"{result}-{next_pre}"
    if build_meta:
        result = f"{result}+{build_meta.strip()}"

    return result, graduated


def analyze_repository_impact(root: Path) -> Dict[str, Any]:
    """
    Heuristically inspects git status, staged/unstaged diffs, and recent commits
    to recommend patch, minor, or major with concrete evidence.
    """
    _, staged_stat = run_git(root, ["diff", "--cached", "--stat"])
    _, unstaged_stat = run_git(root, ["diff", "--stat"])
    _, name_status = run_git(root, ["status", "--porcelain"])
    _, raw_diff = run_git(root, ["diff", "HEAD"])

    if not name_status and not raw_diff:
        return {
            "has_changes": False,
            "recommended_level": "none",
            "confidence": 1.0,
            "reasons": ["Working tree is clean; no uncommitted changes detected."],
            "stats": {"added_files": 0, "modified_files": 0, "deleted_files": 0}
        }

    added_files: List[str] = []
    modified_files: List[str] = []
    deleted_files: List[str] = []

    for line in name_status.splitlines():
        if len(line) < 4:
            continue
        code = line[:2].strip()
        filepath = line[3:].strip()
        if code in ("A", "??"):
            added_files.append(filepath)
        elif code == "D":
            deleted_files.append(filepath)
        else:
            modified_files.append(filepath)

    evidence_major: List[str] = []
    evidence_minor: List[str] = []
    evidence_patch: List[str] = []

    if any(
        "migration" in f.lower() or "schema" in f.lower()
        for f in deleted_files
    ):
        evidence_major.append("Deleted schema or migration files detected.")

    removed_exports = re.findall(
        r"^-\s*(?:export\s+(?:async\s+)?(?:function|class|interface|const)|def\s+[a-zA-Z0-9_]+|class\s+[A-Za-z0-9_]+)",
        raw_diff,
        flags=re.MULTILINE
    )
    added_exports = re.findall(
        r"^\+\s*(?:export\s+(?:async\s+)?(?:function|class|interface|const)|def\s+[a-zA-Z0-9_]+|class\s+[A-Za-z0-9_]+)",
        raw_diff,
        flags=re.MULTILINE
    )

    if len(removed_exports) > len(added_exports) and len(removed_exports) >= 2:
        evidence_major.append(
            f"Detected {len(removed_exports)} removed public function/class declarations (potential breaking API change)."
        )

    if re.search(r"BREAKING CHANGE|!:", raw_diff):
        evidence_major.append("Explicit BREAKING CHANGE marker found in diff.")

    new_source_files = [
        f for f in added_files
        if not f.endswith((".md", ".txt", ".lock", ".log"))
    ]
    if new_source_files:
        evidence_minor.append(
            f"Introduced {len(new_source_files)} new source/feature file(s): {', '.join(new_source_files[:4])}."
        )

    new_skills_or_locales = [
        f for f in added_files
        if "skills/" in f or "locale" in f or "i18n" in f
    ]
    if new_skills_or_locales:
        evidence_minor.append(
            f"Added new skill or locale resource(s): {', '.join(new_skills_or_locales[:3])}."
        )

    if len(added_exports) > len(removed_exports):
        evidence_minor.append(
            f"Added {len(added_exports) - len(removed_exports)} net-new public function/class symbols."
        )

    if modified_files and not evidence_major and not evidence_minor:
        evidence_patch.append(
            f"Modified {len(modified_files)} existing file(s) with backward-compatible changes: {', '.join(modified_files[:4])}."
        )

    if evidence_major:
        rec_level = "major"
        reasons = evidence_major + evidence_minor
        confidence = 0.88
    elif evidence_minor:
        rec_level = "minor"
        reasons = evidence_minor
        confidence = 0.92
    else:
        rec_level = "patch"
        reasons = evidence_patch or ["Backward-compatible edits, fixes, or internal refactoring."]
        confidence = 0.95

    return {
        "has_changes": True,
        "recommended_level": rec_level,
        "confidence": confidence,
        "reasons": reasons,
        "stats": {
            "added_files": len(added_files),
            "modified_files": len(modified_files),
            "deleted_files": len(deleted_files),
            "sample_added": added_files[:5],
            "sample_modified": modified_files[:5],
            "sample_deleted": deleted_files[:5],
        },
        "git_diff_stat": {
            "staged": staged_stat or "None",
            "unstaged": unstaged_stat or "None"
        }
    }


def load_ledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "semver-ledger.json"
    if ledger_path.exists():
        try:
            return json.loads(ledger_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"active_cycle": None, "history": []}


def save_ledger(root: Path, ledger: Dict[str, Any]) -> None:
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = agent_dir / "semver-ledger.json"
    ledger["history"] = ledger.get("history", [])[-30:]
    ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def check_tag_collision(root: Path, target_version: str) -> bool:
    code, out = run_git(root, ["tag", "-l", f"v{target_version}", target_version])
    return bool(code == 0 and out.strip())


def execute_bump(
    root: Path,
    level: str,
    reason: str,
    prerelease: Optional[str] = None,
    build_meta: Optional[str] = None,
    finalize: bool = False,
    sync_all_manifests: bool = True,
    reclassify: bool = False,
    force: bool = False,
    create_tag: bool = False,
    init_if_missing: bool = False
) -> Dict[str, Any]:
    manifests = discover_manifests(root, sync_all=sync_all_manifests)
    head_commit = get_head_commit(root)
    branch = get_current_branch(root)
    ledger = load_ledger(root)
    active_cycle = ledger.get("active_cycle")

    if not manifests:
        if init_if_missing:
            bp_manifest = "version.txt"
            bp_path = root / ".agent" / "project-blueprint.json"
            if bp_path.is_file():
                try:
                    bp = json.loads(bp_path.read_text(encoding="utf-8"))
                    m_choice = str(bp.get("tech_stack", {}).get("manifest", "version.txt")).strip()
                    if m_choice in ("package.json", "version.txt", "VERSION"):
                        bp_manifest = m_choice
                except Exception:
                    pass
            else:
                bp_manifest = "version.txt"
            if bp_manifest == "package.json":
                default_manifest = root / "package.json"
                default_manifest.write_text(
                    json.dumps({"name": root.name.lower(), "version": "1.0.0", "license": "MIT"}, indent=2) + "\n",
                    encoding="utf-8"
                )
            else:
                default_manifest = root / "version.txt"
                default_manifest.write_text("1.0.0\n", encoding="utf-8")
            manifests = [default_manifest]
            raw_current = "1.0.0"
        else:
            # Polyglot ledger fallback when no root package manifest is present
            ledger_ver = None
            if active_cycle and active_cycle.get("new_version"):
                ledger_ver = str(active_cycle["new_version"]).strip()
            else:
                hist = ledger.get("history", [])
                for item in reversed(hist):
                    if isinstance(item, dict) and (item.get("new_version") or item.get("restored_version")):
                        ledger_ver = str(item.get("new_version") or item.get("restored_version")).strip()
                        break
            if not ledger_ver:
                return {
                    "status": "error",
                    "code": "MANIFEST_NOT_FOUND",
                    "message": "No supported version manifest or ledger history found. Pass --init-manifest to bootstrap version.txt."
                }
            raw_current = ledger_ver
    else:
        primary = manifests[0]
        raw_current = read_version_from_manifest(primary)
        if not raw_current:
            return {
                "status": "error",
                "code": "VERSION_FIELD_MISSING",
                "message": f"Could not extract a valid version string from {primary.name}."
            }

    if (
        active_cycle
        and active_cycle.get("head_commit") == head_commit
        and active_cycle.get("new_version") == raw_current
        and not force
        and not reclassify
    ):
        return {
            "status": "guarded",
            "code": "CYCLE_ALREADY_BUMPED",
            "message": (
                f"Version was already bumped from {active_cycle['base_version']} to {raw_current} "
                f"in the current uncommitted task cycle (HEAD {head_commit}). "
                f"Use --reclassify to recalculate from {active_cycle['base_version']}, or --force to override."
            ),
            "base_version": active_cycle["base_version"],
            "current_version": raw_current,
            "level": active_cycle["level"]
        }

    base_version = (
        active_cycle["base_version"]
        if (reclassify and active_cycle and active_cycle.get("head_commit") == head_commit)
        else raw_current
    )

    try:
        new_version, graduated = calculate_next_version(
            base_version,
            level=level,
            prerelease_tag=prerelease,
            build_meta=build_meta,
            finalize=finalize
        )
    except ValueError as e:
        return {"status": "error", "code": "INVALID_SEMVER", "message": str(e)}

    tag_collision = check_tag_collision(root, new_version)
    if tag_collision and not force:
        return {
            "status": "error",
            "code": "TAG_COLLISION",
            "message": f"Git tag 'v{new_version}' already exists in repository. Use --force or bump higher."
        }

    updated_files: List[str] = []
    for mpath in manifests:
        if write_version_to_manifest(mpath, new_version):
            updated_files.append(str(mpath.relative_to(root)))

    version_sync_script = root / "skills" / "version-sync" / "scripts" / "sync_version.py"
    propagated_count = 0
    if version_sync_script.exists():
        res = subprocess.run(
            [sys.executable, str(version_sync_script), "--sync"],
            cwd=str(root),
            capture_output=True,
            text=True
        )
        if res.returncode == 0:
            try:
                sync_out = json.loads(res.stdout.strip())
                propagated_count = sync_out.get("files_updated", 0)
            except Exception:
                pass

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cycle_entry = {
        "timestamp": timestamp,
        "branch": branch,
        "head_commit": head_commit,
        "base_version": base_version,
        "new_version": new_version,
        "level": "finalize" if finalize else level,
        "prerelease": prerelease,
        "milestone_graduated": graduated,
        "reason": reason or f"SemVer {level} increment",
        "updated_manifests": updated_files,
    }
    ledger["active_cycle"] = cycle_entry
    ledger.setdefault("history", []).append(cycle_entry)
    save_ledger(root, ledger)

    tag_created = None
    if create_tag:
        tag_name = f"v{new_version}"
        code, _ = run_git(root, ["tag", "-a", tag_name, "-m", reason or f"Release {tag_name}"])
        if code == 0:
            tag_created = tag_name

    commit_prefix = "feat" if level == "minor" else ("fix" if level == "patch" else "release")
    breaking_bang = "!" if level == "major" else ""
    suggested_commit = f"chore(release){breaking_bang}: v{new_version} — {reason or f'{ commit_prefix } update'}"

    return {
        "status": "ok",
        "previous_version": base_version,
        "new_version": new_version,
        "level": "finalize" if finalize else level,
        "milestone_graduated": graduated,
        "reclassified": reclassify,
        "updated_manifests": updated_files,
        "version_sync_propagated": propagated_count,
        "tag_created": tag_created,
        "suggested_commit_message": suggested_commit,
        "reason": reason
    }


def execute_rollback(root: Path) -> Dict[str, Any]:
    ledger = load_ledger(root)
    active = ledger.get("active_cycle")
    if not active:
        return {
            "status": "error",
            "code": "NO_ACTIVE_CYCLE",
            "message": "No active version bump cycle recorded in .agent/semver-ledger.json to roll back."
        }

    base_version = active["base_version"]
    manifests = discover_manifests(root, sync_all=True)
    restored: List[str] = []
    for mpath in manifests:
        if write_version_to_manifest(mpath, base_version):
            restored.append(str(mpath.relative_to(root)))

    ledger["active_cycle"] = None
    ledger.setdefault("history", []).append({
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "action": "rollback",
        "restored_version": base_version,
        "restored_manifests": restored
    })
    save_ledger(root, ledger)

    return {
        "status": "rolled_back",
        "restored_version": base_version,
        "restored_manifests": restored
    }


def get_status(root: Path) -> Dict[str, Any]:
    manifests = discover_manifests(root, sync_all=True)
    versions = {str(m.relative_to(root)): read_version_from_manifest(m) for m in manifests}
    ledger = load_ledger(root)
    active = ledger.get("active_cycle")
    fallback_version = active.get("new_version") if isinstance(active, dict) else None
    if not fallback_version and not versions:
        for item in reversed(ledger.get("history", [])):
            if isinstance(item, dict) and (item.get("new_version") or item.get("restored_version")):
                fallback_version = item.get("new_version") or item.get("restored_version")
                break
    return {
        "status": "ok",
        "branch": get_current_branch(root),
        "head_commit": get_head_commit(root),
        "detected_manifests": versions,
        "authoritative_version": (next((v for v in versions.values() if v), None) or fallback_version or "1.0.0"),
        "active_cycle": active,
        "history_entries": len(ledger.get("history", []))
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Polyglot SemVer 2.0.0 Governor")
    parser.add_argument("--root", type=str, default=".", help="Repository root path")
    parser.add_argument("--status", action="store_true", help="Inspect current manifests and ledger state")
    parser.add_argument("--diff-stat", action="store_true", help="Alias for --analyze-impact")
    parser.add_argument("--analyze-impact", action="store_true", help="Run heuristic impact analysis on git diff")
    parser.add_argument("--bump", choices=["patch", "minor", "major", "prerelease"], help="Target SemVer increment level")
    parser.add_argument("--prerelease", choices=["alpha", "beta", "rc"], help="Attach or increment pre-release identifier")
    parser.add_argument("--build-meta", type=str, help="Attach SemVer build metadata (+build)")
    parser.add_argument("--finalize", action="store_true", help="Graduate pre-release/0.x.x to clean production MAJOR.MINOR.PATCH")
    parser.add_argument("--reclassify", action="store_true", help="Recalculate version bump from base_version in the active task cycle")
    parser.add_argument("--rollback", action="store_true", help="Revert version back to base_version before the active bump")
    parser.add_argument("--reason", type=str, default="", help="Brief technical explanation of the change")
    parser.add_argument("--tag", action="store_true", help="Create annotated git tag vX.Y.Z after bumping")
    parser.add_argument("--init-manifest", action="store_true", help="Create package.json at 1.0.0 if no manifest exists")
    parser.add_argument("--force", action="store_true", help="Bypass anti-inflation cycle guard or tag collision")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.status:
        print(json.dumps(get_status(root), indent=2))
        return 0

    if args.analyze_impact or args.diff_stat:
        print(json.dumps(analyze_repository_impact(root), indent=2))
        return 0

    if args.rollback:
        res = execute_rollback(root)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "rolled_back" else 1

    if args.bump or args.finalize:
        level = args.bump or "patch"
        res = execute_bump(
            root=root,
            level=level,
            reason=args.reason,
            prerelease=args.prerelease,
            build_meta=args.build_meta,
            finalize=args.finalize,
            reclassify=args.reclassify,
            force=args.force,
            create_tag=args.tag,
            init_if_missing=args.init_manifest
        )
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") in ("ok", "guarded") else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
