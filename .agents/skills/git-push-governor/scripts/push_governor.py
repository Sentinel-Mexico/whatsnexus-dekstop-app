#!/usr/bin/env python3
"""
Deterministic Git Push & Dual-Changelog Governor (v2.0.0) for Sentinel Mexico.
Subsystems:
1. Branch, Remote & Working Tree Discovery (--discover)
2. Direct Neural Link with semver-governor (.agent/semver-ledger.json) + Polyglot Fallback
3. Idempotent Keep-a-Changelog Synchronizer for changelog.md (main) and changelog-dev.md (dev)
4. Pre-Push Pipeline Hooks (version-sync & repo-graph-index)
5. Atomic Release Commit, Multi-Branch Fast-Forward/Merge Sync & Remote Push (--execute)
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MANIFEST_PRIORITY = [
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "pubspec.yaml",
    "composer.json",
    "version.txt",
    "VERSION",
]


def resolve_changelog_filename(root: Path, canonical: str) -> str:
    """
    Case-insensitive changelog lookup preventing duplicate CHANGELOG.md / changelog.md
    or CHANGELOG-dev.md / changelog-dev.md on case-sensitive Linux filesystems.
    """
    target_low = canonical.lower()
    if root.is_dir():
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if entry.is_file() and entry.name.lower() == target_low:
                return entry.name
    return canonical


def run_git(root: Path, args: List[str]) -> Tuple[int, str, str]:
    res = subprocess.run(
        ["git"] + args,
        cwd=str(root),
        capture_output=True,
        text=True,
        errors="replace"
    )
    return res.returncode, res.stdout.strip(), res.stderr.strip()


def load_semver_ledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "semver-ledger.json"
    if ledger_path.exists():
        try:
            return json.loads(ledger_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"active_cycle": None, "history": []}


def close_semver_ledger_cycle(root: Path, pushed_targets: List[str], commit_hash: str) -> None:
    ledger_path = root / ".agent" / "semver-ledger.json"
    if not ledger_path.exists():
        return
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        active = ledger.get("active_cycle")
        if active:
            active["pushed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            active["pushed_branches"] = pushed_targets
            active["release_commit"] = commit_hash
            ledger["active_cycle"] = None
            ledger.setdefault("history", []).append(active)
            ledger["history"] = ledger["history"][-30:]
            ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except Exception:
        pass


def detect_polyglot_version(root: Path) -> str:
    ledger = load_semver_ledger(root)
    active = ledger.get("active_cycle")
    if active and active.get("new_version"):
        return str(active["new_version"]).strip()

    for name in MANIFEST_PRIORITY:
        path = root / name
        if not path.exists() or not path.is_file():
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        if name in ("package.json", "composer.json"):
            try:
                v = json.loads(content).get("version")
                if v:
                    return str(v).strip()
            except Exception:
                pass
        elif name in ("pyproject.toml", "Cargo.toml"):
            m = re.search(r'^\s*version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
            if m:
                return m.group(1).strip()
        elif name == "pubspec.yaml":
            m = re.search(r'^\s*version\s*:\s*["\']?([^"\'\s+#]+)', content, re.MULTILINE)
            if m:
                return m.group(1).strip()
        elif name in ("version.txt", "VERSION"):
            for line in content.splitlines():
                cleaned = line.strip().lstrip("vV")
                if re.match(r"^\d+\.\d+\.\d+", cleaned):
                    return cleaned
    return "1.0.0"


def discover_state(root: Path) -> Dict[str, Any]:
    _, status_out, _ = run_git(root, ["status", "--porcelain"])
    _, branch_out, _ = run_git(root, ["branch", "--format=%(refname:short)"])
    _, current_branch, _ = run_git(root, ["branch", "--show-current"])
    _, remotes_out, _ = run_git(root, ["remote"])

    code_u, unpushed_out, _ = run_git(root, ["log", "@{u}..HEAD", "--oneline"])
    if code_u != 0:
        code_r, unpushed_out, _ = run_git(root, ["log", f"origin/{current_branch}..HEAD", "--oneline"])
        unpushed_count = len(unpushed_out.splitlines()) if code_r == 0 and unpushed_out else 0
    else:
        unpushed_count = len(unpushed_out.splitlines()) if unpushed_out else 0

    local_branches = [b.strip() for b in branch_out.splitlines() if b.strip()]
    remotes = [r.strip() for r in remotes_out.splitlines() if r.strip()]

    ledger = load_semver_ledger(root)
    active_cycle = ledger.get("active_cycle")
    current_version = detect_polyglot_version(root)

    modified_files = []
    for line in status_out.splitlines():
        if len(line) > 3:
            modified_files.append(line[3:].strip())

    return {
        "status": "ok",
        "has_uncommitted": len(status_out) > 0,
        "uncommitted_count": len(modified_files),
        "sample_modified_files": modified_files[:10],
        "unpushed_commits": unpushed_count,
        "current_branch": current_branch or "detached",
        "branches": local_branches,
        "has_dev_branch": "dev" in local_branches,
        "has_main_branch": "main" in local_branches,
        "remotes": remotes,
        "default_remote": "origin" if "origin" in remotes else (remotes[0] if remotes else None),
        "current_version": current_version,
        "semver_active_cycle": active_cycle,
        "ready_for_push": (len(status_out) > 0 or unpushed_count > 0 or active_cycle is not None)
    }


def collect_delta_highlights(root: Path, limit: int = 8) -> List[str]:
    """
    Collects recent commits since the last tag (or last N commits) plus currently
    uncommitted file changes so the changelog reflects the actual current task.
    """
    highlights: List[str] = []

    _, status_out, _ = run_git(root, ["status", "--porcelain"])
    added, modified, deleted = [], [], []
    for line in status_out.splitlines():
        if len(line) < 4:
            continue
        code = line[:2].strip()
        fpath = line[3:].strip()
        if fpath.lower() in ("changelog.md", "changelog-dev.md") or fpath == ".agent/semver-ledger.json":
            continue
        if code in ("A", "??"):
            added.append(fpath)
        elif code == "D":
            deleted.append(fpath)
        else:
            modified.append(fpath)

    if added:
        highlights.append(f"- **Archivos/Módulos añadidos ({len(added)}):** `{', '.join(added[:5])}`")
    if modified:
        highlights.append(f"- **Archivos actualizados ({len(modified)}):** `{', '.join(modified[:6])}`")
    if deleted:
        highlights.append(f"- **Archivos eliminados ({len(deleted)}):** `{', '.join(deleted[:4])}`")

    code_tag, last_tag, _ = run_git(root, ["describe", "--tags", "--abbrev=0"])
    if code_tag == 0 and last_tag:
        code_log, log_out, _ = run_git(root, ["log", f"{last_tag}..HEAD", f"-n{limit}", "--pretty=format:- %s (`%h`)"])
    else:
        code_log, log_out, _ = run_git(root, ["log", f"-n{min(limit, 5)}", "--pretty=format:- %s (`%h`)"])

    if code_log == 0 and log_out:
        for line in log_out.splitlines():
            if line.strip() and line.strip() not in highlights:
                highlights.append(line.strip())

    if not highlights:
        highlights.append("- Sincronización y mejoras del ciclo de desarrollo actual.")

    return highlights


def update_changelog_idempotent(
    root: Path,
    file_name: str,
    version: str,
    level: str,
    reason: str,
    highlights: List[str]
) -> str:
    """
    Updates changelog.md or changelog-dev.md adhering to Keep a Changelog & SemVer.
    If section ## [version] already exists, replaces it idempotently instead of duplicating.
    """
    target = root / file_name
    date_str = datetime.now().strftime("%Y-%m-%d")
    highlights_md = "\n".join(highlights)
    level_badge = level.upper() if level else "RELEASE"

    section_block = (
        f"## [{version}] - {date_str} ({level_badge})\n"
        f"### Resumen\n"
        f"- {reason}\n\n"
        f"### Cambios Detallados\n"
        f"{highlights_md}\n"
    )

    header_title = (
        "# CHANGELOG — Producción (`main`)\n\n"
        "Registro oficial de versiones estables bajo estándar [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [SemVer 2.0.0](https://semver.org/).\n"
        if file_name.lower() == "changelog.md"
        else "# CHANGELOG-DEV — Desarrollo (`dev`)\n\n"
             "Bitácora continua de iteraciones, entregas de sprint y cambios en rama de desarrollo gobernada por `semver-governor`.\n"
    )

    if not target.exists():
        content = f"{header_title}\n{section_block}"
        target.write_text(content, encoding="utf-8")
        return str(target.relative_to(root))

    current_content = target.read_text(encoding="utf-8", errors="replace")

    pattern = re.compile(
        rf"^## \[{re.escape(version)}\][^\n]*\n.*?(?=^## \[|\Z)",
        re.MULTILINE | re.DOTALL
    )
    if pattern.search(current_content):
        updated_content = pattern.sub(section_block + "\n", current_content, count=1)
        target.write_text(updated_content, encoding="utf-8")
        return str(target.relative_to(root))

    if "## [Unreleased]" in current_content:
        updated_content = current_content.replace(
            "## [Unreleased]",
            f"## [Unreleased]\n\n{section_block}",
            1
        )
    else:
        m_head = re.search(r"^(#\s+[^\n]+\n+(?:[^\n#]+\n+)*)", current_content)
        if m_head:
            prefix = m_head.group(1).rstrip() + "\n\n"
            rest = current_content[m_head.end():].lstrip()
            updated_content = f"{prefix}{section_block}\n{rest}"
        else:
            updated_content = f"{header_title}\n{section_block}\n{current_content}"

    target.write_text(updated_content, encoding="utf-8")
    return str(target.relative_to(root))


def run_pre_push_hooks(root: Path) -> Dict[str, Any]:
    """
    Automatically triggers version-sync and repo-graph-index if present in workspace.
    """
    hook_results: Dict[str, Any] = {}

    version_sync = root / "skills" / "version-sync" / "scripts" / "sync_version.py"
    if version_sync.exists():
        res = subprocess.run(
            [sys.executable, str(version_sync), "--sync"],
            cwd=str(root),
            capture_output=True,
            text=True
        )
        if res.returncode == 0:
            try:
                hook_results["version_sync"] = json.loads(res.stdout.strip())
            except Exception:
                hook_results["version_sync"] = {"status": "executed"}

    repo_graph = root / "skills" / "repo-graph-index" / "scripts" / "repo_graph.py"
    if repo_graph.exists():
        res = subprocess.run(
            [sys.executable, str(repo_graph), "--sync"],
            cwd=str(root),
            capture_output=True,
            text=True
        )
        if res.returncode == 0:
            try:
                hook_results["repo_graph_index"] = json.loads(res.stdout.strip())
            except Exception:
                hook_results["repo_graph_index"] = {"status": "executed"}

    return hook_results


def sync_changelogs_only(
    root: Path,
    target: str,
    explicit_reason: Optional[str] = None
) -> Dict[str, Any]:
    ledger = load_semver_ledger(root)
    active = ledger.get("active_cycle") or {}

    version = active.get("new_version") or detect_polyglot_version(root)
    level = active.get("level") or "patch"
    reason = explicit_reason or active.get("reason") or "Actualización de ciclo de tarea"
    highlights = collect_delta_highlights(root)

    updated_files: List[str] = []
    dev_changelog = resolve_changelog_filename(root, "CHANGELOG-dev.md")
    main_changelog = resolve_changelog_filename(root, "CHANGELOG.md")
    if target in ("dev", "both", "all"):
        updated_files.append(
            update_changelog_idempotent(root, dev_changelog, version, level, reason, highlights)
        )
    if target in ("main", "both", "all"):
        updated_files.append(
            update_changelog_idempotent(root, main_changelog, version, level, reason, highlights)
        )
    if target not in ("dev", "main", "both", "all", "none"):
        updated_files.append(
            update_changelog_idempotent(root, dev_changelog, version, level, reason, highlights)
        )

    return {
        "status": "ok",
        "target": target,
        "version_recorded": version,
        "level": level,
        "reason": reason,
        "updated_changelogs": updated_files
    }


def execute_full_push_pipeline(
    root: Path,
    target: str,
    explicit_reason: Optional[str] = None,
    commit_message: Optional[str] = None,
    remote: str = "origin",
    create_missing_branches: bool = True
) -> Dict[str, Any]:
    if target == "none":
        return {
            "status": "aborted",
            "message": "Operación de push cancelada por el usuario (opción 'Ninguno'). Los cambios permanecen locales."
        }

    state = discover_state(root)
    ledger = load_semver_ledger(root)
    active = ledger.get("active_cycle") or {}

    version = active.get("new_version") or state["current_version"]
    level = active.get("level") or "patch"
    reason = explicit_reason or active.get("reason") or f"Release v{version}"

    changelog_res = sync_changelogs_only(root, target=target, explicit_reason=reason)
    hooks_res = run_pre_push_hooks(root)

    _, status_after, _ = run_git(root, ["status", "--porcelain"])
    commit_created = False
    final_commit_msg = (
        commit_message
        or active.get("suggested_commit_message")
        or f"chore(release): v{version} — {reason}"
    )

    if status_after:
        run_git(root, ["add", "-A"])
        code_c, _, err_c = run_git(root, ["commit", "-m", final_commit_msg])
        if code_c != 0:
            return {
                "status": "error",
                "code": "COMMIT_FAILED",
                "message": f"Failed to create release commit: {err_c}"
            }
        commit_created = True

    _, head_sha, _ = run_git(root, ["rev-parse", "--short", "HEAD"])
    current_branch = state["current_branch"]

    if target in ("both", "all"):
        target_branches = ["dev", "main"]
    else:
        target_branches = [target]

    pushed_branches: List[str] = []
    push_errors: List[Dict[str, str]] = []

    for br in target_branches:
        if br != current_branch:
            if br not in state["branches"]:
                if create_missing_branches:
                    code_b, _, err_b = run_git(root, ["branch", br, "HEAD"])
                    if code_b != 0:
                        push_errors.append({"branch": br, "error": f"Could not create branch {br}: {err_b}"})
                        continue
                else:
                    push_errors.append({"branch": br, "error": f"Branch '{br}' does not exist locally."})
                    continue
            else:
                code_co, _, err_co = run_git(root, ["checkout", br])
                if code_co != 0:
                    push_errors.append({"branch": br, "error": f"Checkout {br} failed: {err_co}"})
                    continue
                code_m, _, err_m = run_git(root, ["merge", current_branch, "--no-edit"])
                if code_m != 0:
                    run_git(root, ["merge", "--abort"])
                    run_git(root, ["checkout", current_branch])
                    push_errors.append({
                        "branch": br,
                        "error": f"Merge conflict syncing {current_branch} -> {br}: {err_m}"
                    })
                    continue
                run_git(root, ["checkout", current_branch])

        if state["default_remote"]:
            r_name = remote if remote in state["remotes"] else state["default_remote"]
            code_p, out_p, err_p = run_git(root, ["push", "-u", r_name, br])
            if code_p == 0:
                pushed_branches.append(br)
            else:
                push_errors.append({"branch": br, "error": err_p or out_p})
        else:
            push_errors.append({"branch": br, "error": "No Git remote (e.g. 'origin') configured in repository."})

    if pushed_branches:
        close_semver_ledger_cycle(root, pushed_targets=pushed_branches, commit_hash=head_sha)

    return {
        "status": "ok" if not push_errors else ("partial" if pushed_branches else "error"),
        "version_recorded": version,
        "commit_created": commit_created,
        "commit_hash": head_sha,
        "commit_message": final_commit_msg if commit_created else None,
        "updated_changelogs": changelog_res["updated_changelogs"],
        "pre_push_hooks": hooks_res,
        "pushed_branches": pushed_branches,
        "push_errors": push_errors
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Git Push & Changelog Governor v2.0.0")
    parser.add_argument("--root", type=str, default=".", help="Repository root path")
    parser.add_argument("--discover", action="store_true", help="Inspect branches, uncommitted changes, and semver ledger")
    parser.add_argument(
        "--sync-changelog",
        type=str,
        help="Update changelog(s) only without committing/pushing: [dev|main|both|<branch>]"
    )
    parser.add_argument(
        "--execute",
        type=str,
        help="Full atomic pipeline: sync changelog(s), run hooks, commit, and push to [dev|main|both|none|<branch>]"
    )
    parser.add_argument("--reason", type=str, default=None, help="Explicit change summary (auto-read from semver-ledger if omitted)")
    parser.add_argument("--commit-msg", type=str, default=None, help="Custom release commit message")
    parser.add_argument("--remote", type=str, default="origin", help="Target Git remote name (default: origin)")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.discover:
        print(json.dumps(discover_state(root), indent=2, ensure_ascii=False))
        return 0

    if args.sync_changelog:
        res = sync_changelogs_only(root, target=args.sync_changelog, explicit_reason=args.reason)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.execute:
        res = execute_full_push_pipeline(
            root=root,
            target=args.execute,
            explicit_reason=args.reason,
            commit_message=args.commit_msg,
            remote=args.remote
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") in ("ok", "aborted") else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
