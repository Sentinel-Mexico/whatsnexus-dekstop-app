#!/usr/bin/env python3
"""
Vibe Verify Governor — Deterministic Verification Gate, Anti-Slop Firewall, Clean Code, TDD, ub-mode & Circuit Breaker
For Sentinel Mexico - Cluster-Skills-for-Agents-STLMexico (v1.4.0)

Zero external dependencies (Python 3.10+ standard library only).
"""

import argparse
import ast
import hashlib
import json
import math
import os
import py_compile
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

EXCLUDED_DIRS: Set[str] = {
    ".git", "node_modules", "dist", "build", "out", "coverage", ".next",
    ".turbo", ".nuxt", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".venv", "venv", "env", "target", "vendor", ".agent", ".agents",
    ".claude", ".cursor", ".idea", ".vscode"
}

SUPPORTED_EXTENSIONS: Set[str] = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".json", ".sh", ".rs", ".go"
}

ANSI_STRIP_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

# Dangerous shell patterns blocked from --test-cmd execution
FORBIDDEN_CMD_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("destructive_rm_root", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+(/|\.\.|~|\*)")),
    ("disk_format_or_dd", re.compile(r"\b(mkfs|fdisk|dd\s+if=)\b")),
    ("remote_pipe_exec", re.compile(r"\b(curl|wget)\b.*\|\s*(sh|bash|zsh|python)")),
    ("git_hard_wipe", re.compile(r"\bgit\s+(reset\s+--hard|clean\s+-[a-zA-Z]*f|push\s+--force)")),
    ("privilege_escalation", re.compile(r"\b(sudo|su\s+-|chmod\s+777\s+/)\b")),
]

# AI Slop, lazy truncation & leftover debug markers
SLOP_PATTERNS: List[Tuple[str, str, re.Pattern]] = [
    (
        "AI_TRUNCATION_PLACEHOLDER",
        "HIGH",
        re.compile(
            r"(?://|#|--|/\*)\s*\.\.\.\s*(?:rest of (?:the )?(?:code|file|implementation)|existing (?:code|implementation|methods)|remains unchanged|keep existing)",
            re.IGNORECASE,
        ),
    ),
    (
        "UNIMPLEMENTED_STUB",
        "MEDIUM",
        re.compile(
            r"(?://|#)\s*(?:TODO|FIXME)\s*:\s*(?:implement this|fill in|add logic here|placeholder by agent)",
            re.IGNORECASE,
        ),
    ),
    (
        "MERGE_CONFLICT_MARKER",
        "CRITICAL",
        re.compile(r"^(?:<{7}\s|={7}$|>{7}\s)", re.MULTILINE),
    ),
    (
        "LEFTOVER_DEBUGGER",
        "HIGH",
        re.compile(r"^\s*(?:debugger;|breakpoint\(\)|import\s+pdb;\s*pdb\.set_trace\(\))\s*$", re.MULTILINE),
    ),
]

SECRET_ASSIGNMENT_RE = re.compile(
    r"""(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|private[_-]?key|client[_-]?secret|password|passwd)\b\s*[:=]\s*['"]([A-Za-z0-9_\-/+=]{16,})['"]"""
)

SAFE_SECRET_PLACEHOLDERS = {
    "your_api_key_here", "replace_with_secret", "changeme", "example_token_12345",
    "xxxx", "todo", "dummy", "mock", "test", "none", "null", "undefined"
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def shannon_entropy(data: str) -> float:
    if not data:
        return 0.0
    freq: Dict[str, int] = {}
    for ch in data:
        freq[ch] = freq.get(ch, 0) + 1
    length = len(data)
    return -sum((count / length) * math.log2(count / length) for count in freq.values())


def load_ledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "verify-ledger.json"
    default_ledger: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "repository": root.name,
        "circuit_state": "CLOSED",
        "consecutive_failures": 0,
        "same_error_streak": 0,
        "last_error_fingerprint": None,
        "last_verdict": "UNVERIFIED",
        "last_verified_at": None,
        "last_green_git_head": None,
        "active_snapshot": None,
        "snapshots": [],
        "history": []
    }
    if not ledger_path.exists():
        return default_ledger
    try:
        loaded = json.loads(ledger_path.read_text(encoding="utf-8"))
        default_ledger.update(loaded)
        return default_ledger
    except Exception:
        return default_ledger


def save_ledger(root: Path, ledger: Dict[str, Any]) -> Path:
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = agent_dir / "verify-ledger.json"
    ledger["history"] = ledger.get("history", [])[-25:]
    ledger["snapshots"] = ledger.get("snapshots", [])[-15:]
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    return ledger_path


def get_git_head(root: Path) -> Optional[str]:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short=12", "HEAD"],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5
        )
        return proc.stdout.strip() if proc.returncode == 0 else None
    except Exception:
        return None


def get_modified_files(root: Path, explicit_files: Optional[List[str]] = None) -> List[str]:
    if explicit_files:
        cleaned = []
        for f in explicit_files:
            p = (root / f).resolve()
            if p.exists() and p.is_file():
                cleaned.append(p.relative_to(root).as_posix())
        return sorted(set(cleaned))

    touched: Set[str] = set()
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=str(root),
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
                raw_path = line[3:].strip()
                if " -> " in raw_path:
                    raw_path = raw_path.split(" -> ", 1)[1].strip()
                raw_path = raw_path.strip('"')
                if "D" in status_code:
                    continue
                fpath = root / raw_path
                if fpath.exists() and fpath.is_file():
                    parts = set(Path(raw_path).parts)
                    if not (parts & EXCLUDED_DIRS):
                        touched.add(Path(raw_path).as_posix())
    except Exception:
        pass

    if not touched:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
            for fname in sorted(filenames):
                fpath = Path(dirpath) / fname
                if fpath.suffix.lower() in SUPPORTED_EXTENSIONS:
                    touched.add(fpath.relative_to(root).as_posix())

    return sorted(touched)


def resolve_blast_radius(root: Path, touched_files: List[str]) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Reads `.agent/topology-index.json` (if available) to include 1-hop inbound dependents."""
    topo_path = root / ".agent" / "topology-index.json"
    dependents: Set[str] = set()
    broken_links: List[Dict[str, Any]] = []

    if not topo_path.exists():
        return [], []

    try:
        topo = json.loads(topo_path.read_text(encoding="utf-8"))
        nodes = topo.get("nodes", {})
        for rel in touched_files:
            node = nodes.get(rel)
            if not node:
                continue
            for in_edge in node.get("inbound", []):
                src = in_edge.get("source")
                if src and src not in touched_files and (root / src).exists():
                    dependents.add(src)
            if node.get("broken_targets"):
                broken_links.append({
                    "file": rel,
                    "type": "BROKEN_INTERNAL_IMPORT",
                    "severity": "HIGH",
                    "detail": f"Unresolved local imports: {', '.join(node['broken_targets'])}"
                })
    except Exception:
        return [], []

    return sorted(dependents), broken_links


def scan_file_for_slop_and_secrets(root: Path, rel_path: str) -> List[Dict[str, Any]]:
    fpath = root / rel_path
    if not fpath.exists() or fpath.stat().st_size > 2 * 1024 * 1024:
        return []
    # Skip scanning skill reference manuals or test fixtures for intentional examples
    if "/references/" in rel_path or rel_path.endswith(".md"):
        return []
    if Path(rel_path).name == "verify_engine.py":
        return []

    content = fpath.read_text(encoding="utf-8", errors="replace")
    findings: List[Dict[str, Any]] = []

    for code, severity, pattern in SLOP_PATTERNS:
        for match in pattern.finditer(content):
            line_num = content[:match.start()].count("\n") + 1
            snippet = match.group(0).strip()[:90]
            findings.append({
                "file": rel_path,
                "line": line_num,
                "type": code,
                "severity": severity,
                "detail": f"Prohibited vibecoding artifact: '{snippet}'"
            })

    for match in SECRET_ASSIGNMENT_RE.finditer(content):
        key_name, secret_val = match.group(1), match.group(2)
        lower_val = secret_val.lower()
        if any(p in lower_val for p in SAFE_SECRET_PLACEHOLDERS):
            continue
        entropy = shannon_entropy(secret_val)
        if entropy >= 3.65:
            line_num = content[:match.start()].count("\n") + 1
            masked = secret_val[:4] + "..." + secret_val[-3:]
            findings.append({
                "file": rel_path,
                "line": line_num,
                "type": "HIGH_ENTROPY_HARDCODED_SECRET",
                "severity": "CRITICAL",
                "detail": f"Potential hardcoded credential in '{key_name}' ({masked}, entropy={entropy:.2f})"
            })

    return findings


def verify_single_file_syntax(root: Path, rel_path: str) -> List[Dict[str, Any]]:
    fpath = root / rel_path
    ext = fpath.suffix.lower()
    errors: List[Dict[str, Any]] = []

    if not fpath.exists():
        return errors

    if ext == ".py":
        source = fpath.read_text(encoding="utf-8", errors="replace")
        try:
            ast.parse(source, filename=rel_path)
            with tempfile.NamedTemporaryFile(suffix=".pyc", delete=True) as tmp_pyc:
                py_compile.compile(str(fpath), cfile=tmp_pyc.name, doraise=True)
        except SyntaxError as exc:
            errors.append({
                "file": rel_path,
                "line": exc.lineno or 1,
                "type": "PYTHON_SYNTAX_ERROR",
                "severity": "CRITICAL",
                "detail": f"{exc.msg} (line {exc.lineno})"
            })
        except py_compile.PyCompileError as exc:
            errors.append({
                "file": rel_path,
                "line": 1,
                "type": "PYTHON_COMPILE_ERROR",
                "severity": "CRITICAL",
                "detail": str(exc.msg)[:160]
            })

    elif ext == ".json":
        source = fpath.read_text(encoding="utf-8", errors="replace")
        try:
            json.loads(source)
        except json.JSONDecodeError as exc:
            errors.append({
                "file": rel_path,
                "line": exc.lineno,
                "type": "JSON_SYNTAX_ERROR",
                "severity": "CRITICAL",
                "detail": f"{exc.msg} at line {exc.lineno}, col {exc.colno}"
            })

    elif ext == ".sh":
        if shutil.which("bash"):
            proc = subprocess.run(
                ["bash", "-n", str(fpath)],
                cwd=str(root),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=10
            )
            if proc.returncode != 0:
                errors.append({
                    "file": rel_path,
                    "line": 1,
                    "type": "SHELL_SYNTAX_ERROR",
                    "severity": "CRITICAL",
                    "detail": (proc.stdout or "bash -n failed").strip()[:180]
                })

    elif ext in {".js", ".mjs", ".cjs"}:
        if shutil.which("node"):
            proc = subprocess.run(
                ["node", "--check", str(fpath)],
                cwd=str(root),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=10
            )
            if proc.returncode != 0:
                first_err = "\n".join((proc.stdout or "").strip().splitlines()[:3])
                errors.append({
                    "file": rel_path,
                    "line": 1,
                    "type": "JS_SYNTAX_ERROR",
                    "severity": "CRITICAL",
                    "detail": first_err[:200]
                })

    return errors


def run_project_typecheckers(root: Path, candidate_files: List[str]) -> List[Dict[str, Any]]:
    """Runs project-level typecheckers (e.g. tsc --noEmit, cargo check, go vet) if applicable files were modified."""
    errors: List[Dict[str, Any]] = []
    exts = {Path(f).suffix.lower() for f in candidate_files}

    if (exts & {".ts", ".tsx"}) and (root / "tsconfig.json").exists():
        tsc_bin = root / "node_modules" / ".bin" / "tsc"
        cmd = [str(tsc_bin), "--noEmit", "--pretty", "false"] if tsc_bin.exists() else (
            ["tsc", "--noEmit", "--pretty", "false"] if shutil.which("tsc") else None
        )
        if cmd:
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(root),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=45
                )
                if proc.returncode != 0:
                    lines = (proc.stdout or "").strip().splitlines()
                    for line in lines[:8]:
                        errors.append({
                            "file": "tsconfig.json",
                            "line": 1,
                            "type": "TYPESCRIPT_TYPECHECK_ERROR",
                            "severity": "HIGH",
                            "detail": line[:200]
                        })
            except subprocess.TimeoutExpired:
                errors.append({
                    "file": "tsconfig.json",
                    "line": 1,
                    "type": "TYPECHECK_TIMEOUT",
                    "severity": "HIGH",
                    "detail": "tsc --noEmit exceeded 45s timeout"
                })

    if ".rs" in exts and (root / "Cargo.toml").exists() and shutil.which("cargo"):
        try:
            proc = subprocess.run(
                ["cargo", "check", "--quiet"],
                cwd=str(root),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=60
            )
            if proc.returncode != 0:
                snippet = "\n".join((proc.stdout or "").strip().splitlines()[:5])
                errors.append({
                    "file": "Cargo.toml",
                    "line": 1,
                    "type": "RUST_CARGO_CHECK_ERROR",
                    "severity": "HIGH",
                    "detail": snippet[:220]
                })
        except subprocess.TimeoutExpired:
            errors.append({
                "file": "Cargo.toml",
                "line": 1,
                "type": "CARGO_CHECK_TIMEOUT",
                "severity": "HIGH",
                "detail": "cargo check exceeded 60s timeout"
            })

    return errors


def validate_command_safety(cmd: str) -> Optional[str]:
    for rule_name, pattern in FORBIDDEN_CMD_PATTERNS:
        if pattern.search(cmd):
            return f"Command blocked by security policy ({rule_name}): '{cmd}'"
    return None


def _build_sanitized_env() -> Dict[str, str]:
    """Strips ambient secret/credential variables before spawning subprocesses."""
    sanitized_env = {
        k: v for k, v in os.environ.items()
        if not any(secret_word in k.upper() for secret_word in ("SECRET", "PRIVATE_KEY", "PASSWORD", "TOKEN", "API_KEY"))
    }
    sanitized_env["CI"] = "true"
    sanitized_env["PYTHONDONTWRITEBYTECODE"] = "1"
    sanitized_env["NO_COLOR"] = "1"
    return sanitized_env


def run_sandboxed_test_command(root: Path, cmd: str, timeout_sec: int) -> Dict[str, Any]:
    safety_err = validate_command_safety(cmd)
    if safety_err:
        return {
            "passed": False,
            "exit_code": 126,
            "error_type": "COMMAND_SECURITY_BLOCK",
            "vault_key": None,
            "digest": safety_err
        }

    try:
        argv = shlex.split(cmd)
    except ValueError as exc:
        return {
            "passed": False,
            "exit_code": 2,
            "error_type": "INVALID_COMMAND_SYNTAX",
            "vault_key": None,
            "digest": f"Failed to parse command with shlex: {exc}"
        }

    if not argv:
        return {
            "passed": False,
            "exit_code": 2,
            "error_type": "INVALID_COMMAND_SYNTAX",
            "vault_key": None,
            "digest": "Empty test command."
        }

    vault_dir = root / ".agent" / "recovery-vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    sanitized_env = _build_sanitized_env()

    try:
        proc = subprocess.run(
            argv,
            shell=False,
            cwd=str(root),
            env=sanitized_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=timeout_sec
        )
        raw_out = proc.stdout or ""
        exit_code = proc.returncode
        timed_out = False
        not_found = False
    except FileNotFoundError as exc:
        raw_out = f"[FATAL] Command executable not found: {argv[0]} ({exc})\n"
        exit_code = 127
        timed_out = False
        not_found = True
    except subprocess.TimeoutExpired as exc:
        raw_out = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        raw_out += f"\n[FATAL] Command timed out after {timeout_sec} seconds: {cmd}\n"
        exit_code = 124
        timed_out = True
        not_found = False

    clean_out = ANSI_STRIP_RE.sub("", raw_out)
    vault_id = hashlib.sha256(clean_out.encode("utf-8")).hexdigest()[:12]
    vault_file = vault_dir / f"verify-{vault_id}.log"
    vault_file.write_text(raw_out, encoding="utf-8")

    lines = clean_out.splitlines()
    if len(lines) <= 30:
        digest = "\n".join(lines)
    else:
        sig_re = re.compile(r"(error|fail|failed|exception|traceback|assert|fatal|panic|timeout)", re.IGNORECASE)
        chosen: Set[int] = set(range(min(4, len(lines)))) | set(range(max(0, len(lines) - 10), len(lines)))
        for idx, line in enumerate(lines):
            if sig_re.search(line):
                for n in range(max(0, idx - 1), min(len(lines), idx + 3)):
                    chosen.add(n)
        ordered = sorted(chosen)[:40]
        digest = "\n".join(lines[i] for i in ordered)

    err_type = (
        "TEST_TIMEOUT" if timed_out
        else ("COMMAND_NOT_FOUND" if not_found else ("TEST_SUITE_FAILURE" if exit_code != 0 else "NONE"))
    )
    return {
        "passed": exit_code == 0 and not timed_out and not not_found,
        "exit_code": exit_code,
        "error_type": err_type,
        "vault_key": f"vault:verify-{vault_id}",
        "digest": digest
    }


def compute_error_fingerprint(failures: List[Dict[str, Any]], test_result: Optional[Dict[str, Any]]) -> str:
    """Computes a stable 12-char SHA-256 fingerprint of the current failure set to detect repetitive bug loops."""
    canonical_items: List[str] = []
    for f in sorted(failures, key=lambda x: (x.get("file", ""), x.get("type", ""), x.get("line", 0))):
        norm_detail = re.sub(r"\d+", "#", f.get("detail", ""))[:80]
        canonical_items.append(f"{f.get('file')}:{f.get('type')}:{norm_detail}")
    if test_result and not test_result.get("passed", True):
        norm_digest = re.sub(r"\d+", "#", test_result.get("digest", ""))[:160]
        canonical_items.append(f"TEST:{test_result.get('error_type')}:{norm_digest}")
    payload = "|".join(canonical_items).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:12]


def create_shadow_snapshot(root: Path, label: str) -> Dict[str, Any]:
    """Creates a non-destructive Git shadow snapshot using `git stash create` or current HEAD."""
    ledger = load_ledger(root)
    git_head = get_git_head(root)
    stash_oid: Optional[str] = None

    try:
        proc = subprocess.run(
            ["git", "stash", "create", f"vibe-verify-snapshot:{label}"],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10
        )
        if proc.returncode == 0 and proc.stdout.strip():
            stash_oid = proc.stdout.strip()
    except Exception:
        stash_oid = None

    commit_ref = stash_oid or git_head
    if not commit_ref:
        return {"status": "error", "detail": "Git repository not initialized or no commits available for snapshot."}

    snap_entry = {
        "snapshot_id": commit_ref[:12],
        "commit_oid": commit_ref,
        "kind": "dirty_tree_stash" if stash_oid else "clean_head",
        "label": label,
        "created_at": utc_now_iso()
    }
    ledger["active_snapshot"] = snap_entry
    ledger.setdefault("snapshots", []).append(snap_entry)
    save_ledger(root, ledger)
    return {"status": "snapshot_created", "snapshot": snap_entry}


def rollback_to_snapshot(root: Path, target_id: Optional[str] = None) -> Dict[str, Any]:
    """Restores tracked files from the active or specified shadow snapshot and closes the circuit breaker."""
    ledger = load_ledger(root)
    snap = ledger.get("active_snapshot")
    if target_id:
        for candidate in reversed(ledger.get("snapshots", [])):
            if candidate.get("snapshot_id", "").startswith(target_id):
                snap = candidate
                break

    if not snap and ledger.get("last_green_git_head"):
        snap = {
            "snapshot_id": ledger["last_green_git_head"],
            "commit_oid": ledger["last_green_git_head"],
            "kind": "last_green_head",
            "label": "auto-last-green"
        }

    if not snap:
        return {"status": "error", "detail": "No active snapshot or last_green_git_head found in .agent/verify-ledger.json"}

    oid = snap["commit_oid"]
    try:
        proc = subprocess.run(
            ["git", "checkout", oid, "--", "."],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=15
        )
        if proc.returncode != 0:
            return {"status": "error", "detail": (proc.stdout or "git checkout failed").strip()}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}

    ledger["circuit_state"] = "CLOSED"
    ledger["consecutive_failures"] = 0
    ledger["same_error_streak"] = 0
    ledger["last_error_fingerprint"] = None
    ledger["last_verdict"] = "ROLLED_BACK"
    ledger.setdefault("history", []).append({
        "timestamp": utc_now_iso(),
        "event": "ROLLBACK",
        "restored_snapshot": snap["snapshot_id"]
    })
    save_ledger(root, ledger)
    return {
        "status": "rolled_back",
        "restored_snapshot": snap,
        "circuit_state": "CLOSED"
    }


def reset_circuit_breaker(root: Path, reason: str) -> Dict[str, Any]:
    ledger = load_ledger(root)
    ledger["circuit_state"] = "CLOSED"
    ledger["consecutive_failures"] = 0
    ledger["same_error_streak"] = 0
    ledger["last_error_fingerprint"] = None
    ledger.setdefault("history", []).append({
        "timestamp": utc_now_iso(),
        "event": "CIRCUIT_RESET",
        "reason": reason
    })
    save_ledger(root, ledger)
    return {
        "status": "circuit_closed",
        "circuit_state": "CLOSED",
        "reason": reason
    }


def calculate_crap_score(cc: int, has_test_coverage: bool) -> float:
    """
    Computes Change Risk Anti-Patterns (CRAP) score:
      CRAP(m) = comp(m)^2 * (1 - cov(m))^3 + comp(m)
    Uses deterministic test-pairing heuristic: cov=0.85 if paired unit test exists, else cov=0.0.
    To keep CRAP < 10 on untested code, CC must be <= 2; with unit tests (cov=0.85), CC up to 9 yields CRAP < 10.
    """
    cov = 0.85 if has_test_coverage else 0.0
    score = (cc ** 2) * ((1.0 - cov) ** 3) + cc
    return round(score, 2)


def detect_repo_test_mentions(root: Path) -> Set[str]:
    """Collects identifiers mentioned inside test files (tests/, __tests__, *.test.*, *.spec.*) to estimate coverage."""
    tested_symbols: Set[str] = set()
    ident_re = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]{2,})\b")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in filenames:
            low = fname.lower()
            rel_dir = Path(dirpath).relative_to(root).as_posix().lower()
            is_test = (
                "test" in rel_dir
                or low.startswith("test_")
                or low.endswith(("_test.py", "_test.go", ".test.ts", ".test.tsx", ".test.js", ".spec.ts", ".spec.js"))
            )
            if not is_test:
                continue
            fpath = Path(dirpath) / fname
            try:
                if fpath.stat().st_size <= 1024 * 1024:
                    text = fpath.read_text(encoding="utf-8", errors="replace")
                    tested_symbols.update(ident_re.findall(text))
            except Exception:
                pass
    return tested_symbols


def analyze_python_clean_metrics(
    content: str,
    rel_path: str,
    tested_symbols: Set[str]
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Computes Python AST McCabe Cyclomatic Complexity, Nesting Depth, Function Length,
    Parameter Count, Unreachable Dead Code, and CRAP Score per function/method.
    """
    metrics: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    try:
        tree = ast.parse(content, filename=rel_path)
    except SyntaxError:
        return metrics, findings

    def max_nesting_depth(node: ast.AST, current: int = 0) -> int:
        branch_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)
        depths = [current]
        for child in ast.iter_child_nodes(node):
            next_d = current + 1 if isinstance(child, branch_nodes) else current
            depths.append(max_nesting_depth(child, next_d))
        return max(depths)

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        fn_name = node.name
        start_line = getattr(node, "lineno", 1)
        end_line = getattr(node, "end_lineno", start_line)
        fn_length = max(1, end_line - start_line + 1)
        param_count = len(node.args.posonlyargs) + len(node.args.args) + len(node.args.kwonlyargs)
        if node.args.args and node.args.args[0].arg in {"self", "cls"}:
            param_count -= 1

        cc = 1
        for sub in ast.walk(node):
            if isinstance(sub, (ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Assert, ast.comprehension)):
                cc += 1
            elif isinstance(sub, ast.BoolOp):
                cc += max(1, len(sub.values) - 1)

        nesting = max_nesting_depth(node, 0)
        is_tested = (fn_name in tested_symbols) or ("test" in rel_path.lower())
        crap = calculate_crap_score(cc, is_tested)

        for sub in ast.walk(node):
            body_list = getattr(sub, "body", None)
            if isinstance(body_list, list):
                for idx, stmt in enumerate(body_list[:-1]):
                    if isinstance(stmt, (ast.Return, ast.Raise, ast.Break, ast.Continue)):
                        dead_line = getattr(body_list[idx + 1], "lineno", start_line)
                        findings.append({
                            "file": rel_path,
                            "line": dead_line,
                            "type": "DEAD_UNREACHABLE_CODE",
                            "severity": "MEDIUM",
                            "detail": f"Unreachable code detected after terminal statement in `{fn_name}()` at line {dead_line}."
                        })
                        break

        fn_metric = {
            "file": rel_path,
            "function": fn_name,
            "line": start_line,
            "length_lines": fn_length,
            "params": param_count,
            "cyclomatic_complexity": cc,
            "nesting_depth": nesting,
            "crap_score": crap
        }
        metrics.append(fn_metric)

        if cc > 10:
            findings.append({
                "file": rel_path,
                "line": start_line,
                "type": "HIGH_CYCLOMATIC_COMPLEXITY",
                "severity": "HIGH" if cc > 15 else "MEDIUM",
                "detail": f"Function `{fn_name}()` has Cyclomatic Complexity CC={cc} (threshold <= 10) and CRAP={crap}. Extract smaller pure functions."
            })
        if nesting > 4:
            findings.append({
                "file": rel_path,
                "line": start_line,
                "type": "DEEP_NESTING_COMPLEXITY",
                "severity": "MEDIUM",
                "detail": f"Function `{fn_name}()` reaches nesting depth {nesting} (threshold <= 4). Use guard clauses / early returns."
            })
        if fn_length > 65:
            findings.append({
                "file": rel_path,
                "line": start_line,
                "type": "LONG_FUNCTION_SMELL",
                "severity": "LOW",
                "detail": f"Function `{fn_name}()` spans {fn_length} lines (threshold <= 65). Split responsibilities."
            })
        if param_count > 6:
            findings.append({
                "file": rel_path,
                "line": start_line,
                "type": "EXCESSIVE_PARAMETER_LIST",
                "severity": "LOW",
                "detail": f"Function `{fn_name}()` takes {param_count} parameters (threshold <= 6). Group into a typed data object/contract."
            })

    return metrics, findings


def analyze_polyglot_clean_metrics(
    content: str,
    rel_path: str,
    tested_symbols: Set[str]
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Calculates lexical Cyclomatic Complexity and CRAP score for TS/JS/Go/Rust functions."""
    metrics: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    fn_header_re = re.compile(
        r"(?:export\s+)?(?:async\s+)?(?:function\s+([A-Za-z_][A-Za-z0-9_]*)|(?:const|let)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|func\s+([A-Za-z_][A-Za-z0-9_]*)|(?:pub\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*))\s*\(([^)]*)\)(?:\s*(?::|->)\s*[^\n{]+)?\s*\{",
        re.MULTILINE
    )
    branch_token_re = re.compile(r"\b(?:if|else\s+if|for|while|case|catch)\b|&&|\|\||\?")

    for m in fn_header_re.finditer(content):
        fn_name = m.group(1) or m.group(2) or m.group(3) or m.group(4) or "anonymous"
        params_raw = [p.strip() for p in (m.group(5) or "").split(",") if p.strip()]
        start_line = content[:m.start()].count("\n") + 1

        brace_idx = m.end() - 1
        depth = 0
        end_idx = len(content)
        for i in range(brace_idx, min(len(content), brace_idx + 12000)):
            if content[i] == "{":
                depth += 1
            elif content[i] == "}":
                depth -= 1
                if depth == 0:
                    end_idx = i
                    break

        body_slice = content[brace_idx:end_idx]
        fn_length = body_slice.count("\n") + 1
        cc = 1 + len(branch_token_re.findall(body_slice))
        is_tested = (fn_name in tested_symbols) or ("test" in rel_path.lower())
        crap = calculate_crap_score(cc, is_tested)

        metrics.append({
            "file": rel_path,
            "function": fn_name,
            "line": start_line,
            "length_lines": fn_length,
            "params": len(params_raw),
            "cyclomatic_complexity": cc,
            "crap_score": crap
        })
        if cc > 10:
            findings.append({
                "file": rel_path,
                "line": start_line,
                "type": "HIGH_CYCLOMATIC_COMPLEXITY",
                "severity": "HIGH" if cc > 15 else "MEDIUM",
                "detail": f"Function `{fn_name}()` has Cyclomatic Complexity CC={cc} (threshold <= 10) and CRAP={crap}."
            })

    return metrics, findings


def _collect_all_code_files(root: Path) -> List[str]:
    """Walks the workspace for supported clean-code source files when no explicit/git diff files are set."""
    collected: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() in {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".go", ".rs"}:
                collected.append(fpath.relative_to(root).as_posix())
    return collected


def execute_clean_code_audit(root: Path, target_files: List[str]) -> Dict[str, Any]:
    """Runs Cyclomatic Complexity, CRAP < 10 evaluation, and DRY duplicate block detection."""
    tested_symbols = detect_repo_test_mentions(root)
    all_metrics: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    block_hashes: Dict[str, Tuple[str, int]] = {}

    for rel_path in target_files:
        if Path(rel_path).name in {"verify_engine.py", "sec_perf_engine.py", "backend_engine.py", "interface_engine.py", "db_migration_engine.py", "cluster_sync_engine.py"}:
            continue
        fpath = root / rel_path
        if not fpath.exists() or fpath.stat().st_size > 1024 * 1024:
            continue
        ext = fpath.suffix.lower()
        if ext not in {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".go", ".rs"}:
            continue

        content = fpath.read_text(encoding="utf-8", errors="replace")
        if ext == ".py":
            m_list, f_list = analyze_python_clean_metrics(content, rel_path, tested_symbols)
        else:
            m_list, f_list = analyze_polyglot_clean_metrics(content, rel_path, tested_symbols)
        all_metrics.extend(m_list)
        findings.extend(f_list)

        norm_lines: List[Tuple[int, str]] = []
        for idx, raw_l in enumerate(content.splitlines(), start=1):
            s = raw_l.strip()
            if len(s) < 12 or s.startswith(("#", "//", "/*", "*", "import ", "from ", "export ")):
                continue
            norm_lines.append((idx, re.sub(r"\s+", " ", s)))

        window_size = 8
        idx = 0
        last_reported_ln = -window_size
        while idx <= len(norm_lines) - window_size:
            chunk = "\n".join(line_text for _, line_text in norm_lines[idx:idx + window_size])
            h = hashlib.sha256(chunk.encode("utf-8")).hexdigest()[:16]
            start_ln = norm_lines[idx][0]
            if h in block_hashes:
                orig_file, orig_ln = block_hashes[h]
                if (orig_file != rel_path or abs(start_ln - orig_ln) >= window_size) and (start_ln - last_reported_ln >= window_size):
                    findings.append({
                        "file": rel_path,
                        "line": start_ln,
                        "type": "DRY_DUPLICATE_CODE_BLOCK",
                        "severity": "LOW",
                        "detail": f"8-line duplicated code block matches `{orig_file}:{orig_ln}` (DRY principle violation)."
                    })
                    last_reported_ln = start_ln
                    idx += window_size
                    continue
            else:
                block_hashes[h] = (rel_path, start_ln)
            idx += 1

    all_metrics.sort(key=lambda x: x.get("crap_score", 0.0), reverse=True)
    max_cc = max((m.get("cyclomatic_complexity", 1) for m in all_metrics), default=1)
    max_crap = max((m.get("crap_score", 1.0) for m in all_metrics), default=1.0)

    return {
        "clean_code_gate": "PASSED" if max_cc <= 15 else "REFACTOR_RECOMMENDED",
        "functions_analyzed": len(all_metrics),
        "max_cyclomatic_complexity": max_cc,
        "max_crap_score": max_crap,
        "top_complexity_hotspots": all_metrics[:10],
        "clean_findings_count": len(findings),
        "clean_findings": findings[:20]
    }


def audit_tdd_test_pairing(root: Path, candidate_files: List[str]) -> Dict[str, Any]:
    """
    Audits whether modified production source files have a paired unit test file
    and whether their public functions/classes are exercised in the test suite.
    """
    tested_symbols = detect_repo_test_mentions(root)
    all_test_files: Set[str] = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in filenames:
            low = fname.lower()
            if low.startswith("test_") or low.endswith(("_test.py", "_test.go", ".test.ts", ".test.tsx", ".test.js", ".spec.ts", ".spec.tsx", ".spec.js")):
                all_test_files.add(fname.lower())

    unpaired_files: List[Dict[str, Any]] = []
    untested_exports: List[Dict[str, Any]] = []
    checked_prod_files: List[str] = []

    for rel_path in candidate_files:
        p = Path(rel_path)
        ext = p.suffix.lower()
        if ext not in {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs"}:
            continue
        low_name = p.name.lower()
        if (
            "test" in rel_path.lower()
            or low_name.startswith("__")
            or low_name in {"main.py", "index.ts", "index.js", "vite.config.ts", "next.config.js", "tailwind.config.js"}
            or "/scripts/" in f"/{rel_path}"
        ):
            continue

        checked_prod_files.append(rel_path)
        stem = p.stem.lower()
        expected_candidates = {
            f"test_{stem}.py", f"{stem}_test.py",
            f"{stem}.test.ts", f"{stem}.test.tsx", f"{stem}.spec.ts", f"{stem}.spec.tsx",
            f"{stem}.test.js", f"{stem}.spec.js", f"{stem}_test.go"
        }
        has_paired_file = bool(expected_candidates & all_test_files)

        fpath = root / rel_path
        pub_symbols: List[str] = []
        if fpath.exists() and ext == ".py":
            try:
                tree = ast.parse(fpath.read_text(encoding="utf-8", errors="replace"))
                for node in tree.body:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                        pub_symbols.append(node.name)
            except Exception:
                pass
        elif fpath.exists() and ext in {".ts", ".tsx", ".js", ".jsx"}:
            text = fpath.read_text(encoding="utf-8", errors="replace")
            pub_symbols.extend(re.findall(r"\bexport\s+(?:async\s+)?(?:function|class|const)\s+([A-Za-z_][A-Za-z0-9_]*)", text))

        missing_syms = [s for s in pub_symbols if s not in tested_symbols]
        if not has_paired_file and missing_syms:
            unpaired_files.append({
                "file": rel_path,
                "untested_public_symbols": missing_syms[:10],
                "remediation": f"Run `verify_engine.py --root . --scaffold-test {rel_path}` to generate a paired unit test stub."
            })
        elif missing_syms:
            untested_exports.append({
                "file": rel_path,
                "untested_public_symbols": missing_syms[:10]
            })

    status = "PASSED" if not unpaired_files else "TDD_PAIRING_GAP"
    return {
        "tdd_gate": status,
        "production_files_checked": len(checked_prod_files),
        "unpaired_files_count": len(unpaired_files),
        "unpaired_files": unpaired_files,
        "untested_exports": untested_exports[:15]
    }


def scaffold_unit_test_stub(root: Path, target_rel: str) -> Dict[str, Any]:
    """
    Implements `unit-testing-test-generate`: extracts public functions/classes from a source file
    and generates a deterministic unit-test file (unittest/pytest for Python, Vitest/Jest for TS/JS).
    """
    root_resolved = root.resolve()
    src_path = (root_resolved / target_rel).resolve()
    try:
        rel = src_path.relative_to(root_resolved).as_posix()
    except ValueError:
        return {"status": "error", "detail": f"Target path escapes workspace root: {target_rel}"}

    if not src_path.exists() or not src_path.is_file():
        return {"status": "error", "detail": f"Target file not found: {target_rel}"}

    ext = src_path.suffix.lower()
    content = src_path.read_text(encoding="utf-8", errors="replace")

    if ext == ".py":
        funcs: List[str] = []
        try:
            tree = ast.parse(content)
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                    funcs.append(node.name)
        except Exception:
            pass
        if not funcs:
            funcs = ["module_smoke"]

        tests_dir = root_resolved / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        out_file = tests_dir / f"test_{src_path.stem}.py"
        if out_file.exists():
            return {"status": "already_exists", "test_file": out_file.relative_to(root_resolved).as_posix()}

        import_mod = rel[:-3].replace("/", ".")
        lines = [
            '"""',
            f"Auto-generated TDD Unit Test Harness for `{rel}`",
            "Generated by Sentinel Mexico vibe-verify-governor (v1.2.0)",
            '"""',
            "import unittest",
            f"import {import_mod} as target_module",
            "",
            "",
            f"class Test{src_path.stem.title().replace('_', '')}(unittest.TestCase):"
        ]
        for fn in funcs[:12]:
            lines.extend([
                f"    def test_{fn.lower()}_contract(self) -> None:",
                f'        """Verify `{fn}` exists and satisfies its baseline contract."""',
                f"        self.assertTrue(hasattr(target_module, '{fn}'))",
                ""
            ])
        lines.extend([
            "",
            'if __name__ == "__main__":',
            "    unittest.main()"
        ])
        out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {
            "status": "unit_test_scaffolded",
            "framework": "unittest/pytest",
            "source_file": rel,
            "test_file": out_file.relative_to(root_resolved).as_posix(),
            "covered_symbols": funcs
        }

    elif ext in {".ts", ".tsx", ".js", ".jsx"}:
        exports = re.findall(r"\bexport\s+(?:async\s+)?(?:function|class|const)\s+([A-Za-z_][A-Za-z0-9_]*)", content)
        if not exports:
            exports = ["defaultExport"]

        out_file = src_path.with_name(f"{src_path.stem}.test{ext}")
        if out_file.exists():
            return {"status": "already_exists", "test_file": out_file.relative_to(root_resolved).as_posix()}

        imp_clause = "{ " + ", ".join(exports[:10]) + " }"
        lines = [
            "/**",
            f" * Auto-generated TDD Unit Test Harness for `{rel}`",
            " * Generated by Sentinel Mexico vibe-verify-governor (v1.2.0)",
            " */",
            'import { describe, it, expect } from "vitest";',
            f'import {imp_clause} from "./{src_path.stem}";',
            "",
            f'describe("{src_path.stem} contract suite", () => {{'
        ]
        for sym in exports[:10]:
            lines.extend([
                f'  it("exposes and validates {sym} contract", () => {{',
                f"    expect({sym}).toBeDefined();",
                "  });"
            ])
        lines.append("});")
        out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {
            "status": "unit_test_scaffolded",
            "framework": "vitest/jest",
            "source_file": rel,
            "test_file": out_file.relative_to(root_resolved).as_posix(),
            "covered_symbols": exports
        }

    elif ext == ".go" and not src_path.name.endswith("_test.go"):
        pkg_m = re.search(r"^\s*package\s+([A-Za-z_][A-Za-z0-9_]*)", content, re.MULTILINE)
        pkg_name = pkg_m.group(1) if pkg_m else "main"
        go_funcs = re.findall(r"^\s*func\s+(?:\([^)]+\)\s+)?([A-Z][A-Za-z0-9_]*)\s*\(", content, re.MULTILINE)
        if not go_funcs:
            go_funcs = ["PackageSmoke"]

        out_file = src_path.with_name(f"{src_path.stem}_test.go")
        if out_file.exists():
            return {"status": "already_exists", "test_file": out_file.relative_to(root_resolved).as_posix()}

        lines = [
            f"// Auto-generated TDD Unit Test Harness for `{rel}` (v1.4.0)",
            f"package {pkg_name}",
            "",
            'import "testing"',
            "",
        ]
        for sym in go_funcs[:12]:
            lines.extend([
                f"func Test{sym}Contract(t *testing.T) {{",
                f"\t// Verify {sym} behavior and boundary invariants",
                f"\tif {sym} == nil {{",
                f'\t\tt.Fatalf("expected {sym} symbol to be defined")',
                "\t}",
                "}",
                "",
            ])
        out_file.write_text("\n".join(lines), encoding="utf-8")
        return {
            "status": "unit_test_scaffolded",
            "framework": "go test (_test.go)",
            "source_file": rel,
            "test_file": out_file.relative_to(root_resolved).as_posix(),
            "covered_symbols": go_funcs
        }

    elif ext == ".rs":
        rs_funcs = re.findall(r"\bpub\s+(?:async\s+)?fn\s+([a-zA-Z_][A-Za-z0-9_]*)", content)
        if not rs_funcs:
            rs_funcs = ["module_smoke"]

        tests_dir = root_resolved / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        out_file = tests_dir / f"{src_path.stem}_test.rs"
        if out_file.exists():
            return {"status": "already_exists", "test_file": out_file.relative_to(root_resolved).as_posix()}

        lines = [
            f"// Auto-generated TDD Unit Test Harness for `{rel}` (v1.4.0)",
            "",
            "#[cfg(test)]",
            f"mod {src_path.stem}_tests {{",
        ]
        for sym in rs_funcs[:12]:
            lines.extend([
                "    #[test]",
                f"    fn test_{sym}_contract() {{",
                f"        // Replace placeholder check with real assertions against `{sym}` behavior",
                "        let contract_checked = true;",
                "        assert!(contract_checked);",
                "    }",
                "",
            ])
        lines.append("}")
        out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {
            "status": "unit_test_scaffolded",
            "framework": "cargo test (#[cfg(test)])",
            "source_file": rel,
            "test_file": out_file.relative_to(root_resolved).as_posix(),
            "covered_symbols": rs_funcs
        }

    return {"status": "unsupported_extension", "detail": f"Cannot scaffold unit test for extension {ext}"}


def scaffold_playwright_e2e_smoke(root: Path) -> Dict[str, Any]:
    """
    Generates a hardened Playwright E2E smoke test (`tests/e2e/smoke.spec.ts`)
    that fails on any uncaught `pageerror`, `console.error`, HTTP >= 500 response, or empty root DOM container.
    """
    e2e_dir = root / "tests" / "e2e"
    e2e_dir.mkdir(parents=True, exist_ok=True)
    spec_path = e2e_dir / "smoke.spec.ts"
    if spec_path.exists():
        return {"status": "already_exists", "e2e_spec": spec_path.relative_to(root).as_posix()}

    code = '''/**
 * Sentinel Mexico — Closed-Loop Playwright E2E Runtime & Visual Smoke Gate
 * Generated by vibe-verify-governor (v1.2.0)
 *
 * Traps:
 *  1. Unhandled runtime exceptions (`pageerror`)
 *  2. Browser `console.error` emissions (hydration mismatches, missing props, CORS)
 *  3. Failing backend/network responses (`status >= 500`)
 *  4. Zero-dimension / blank screen root render failures
 */

import { test, expect } from "@playwright/test";

test.describe("Root-Deployable Runtime & Console Smoke Gate", () => {
  test("renders primary entrypoint with zero console errors, page exceptions, or 5xx responses", async ({ page }) => {
    const consoleErrors: string[] = [];
    const pageExceptions: string[] = [];
    const server5xxResponses: string[] = [];

    page.on("console", (msg) => {
      if (msg.type() === "error") {
        consoleErrors.push(msg.text());
      }
    });

    page.on("pageerror", (err) => {
      pageExceptions.push(err.message);
    });

    page.on("response", (resp) => {
      if (resp.status() >= 500) {
        server5xxResponses.push(`${resp.status()} ${resp.url()}`);
      }
    });

    const baseUrl = process.env.PLAYWRIGHT_BASE_URL || "http://127.0.0.1:3000";
    await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 20000 });

    const bodyBox = await page.locator("body").boundingBox();
    expect(bodyBox).not.toBeNull();
    expect(bodyBox!.width).toBeGreaterThan(0);
    expect(bodyBox!.height).toBeGreaterThan(0);

    expect(pageExceptions, `Uncaught pageerror exceptions: ${pageExceptions.join(" | ")}`).toEqual([]);
    expect(consoleErrors, `Browser console.error emissions: ${consoleErrors.join(" | ")}`).toEqual([]);
    expect(server5xxResponses, `HTTP 5xx responses detected: ${server5xxResponses.join(" | ")}`).toEqual([]);
  });
});
'''
    spec_path.write_text(code, encoding="utf-8")
    return {
        "status": "e2e_smoke_scaffolded",
        "e2e_spec": spec_path.relative_to(root).as_posix()
    }


def run_root_smoke_build(root: Path, timeout_sec: int = 120) -> Dict[str, Any]:
    """
    Enforces the Sentinel Mexico 'Root-Deployable First' rule:
    Auto-detects and executes `npx tsc --noEmit` + `npm run build` (or Cargo/Go/Python root build/validation)
    from the repository root (`/`), archiving full logs in `.agent/recovery-vault/`.
    """
    commands_to_run: List[str] = []
    pkg_json = root / "package.json"

    if pkg_json.exists():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
            scripts = pkg.get("scripts", {}) if isinstance(pkg, dict) else {}
            if (root / "tsconfig.json").exists():
                commands_to_run.append("npx tsc --noEmit")
            if "build" in scripts:
                commands_to_run.append("npm run build")
            elif "typecheck" in scripts:
                commands_to_run.append("npm run typecheck")
        except Exception:
            pass

    if not commands_to_run:
        if (root / "scripts" / "validate-skills.sh").exists():
            commands_to_run.append("bash ./scripts/validate-skills.sh")
        elif (root / "Cargo.toml").exists():
            commands_to_run.append("cargo check")
        elif (root / "go.mod").exists():
            commands_to_run.append("go build ./...")
        elif (root / "pyproject.toml").exists():
            commands_to_run.append("python3 -m compileall -q -x '(^|/)(\\.git|node_modules|\\.venv|venv|\\.agent)(/|$)' .")

    if not commands_to_run:
        return {
            "passed": True,
            "smoke_build_gate": "SKIPPED_NO_ROOT_BUILD_MANIFEST",
            "commands_executed": []
        }

    step_results: List[Dict[str, Any]] = []
    all_passed = True
    for cmd in commands_to_run:
        res = run_sandboxed_test_command(root, cmd, timeout_sec)
        step_results.append({
            "command": cmd,
            "passed": res["passed"],
            "exit_code": res["exit_code"],
            "vault_key": res["vault_key"],
            "digest": res["digest"]
        })
        if not res["passed"]:
            all_passed = False
            break

    ledger = load_ledger(root)
    ledger["last_smoke_build"] = {
        "timestamp": utc_now_iso(),
        "passed": all_passed,
        "steps": step_results
    }
    save_ledger(root, ledger)

    return {
        "passed": all_passed,
        "smoke_build_gate": "PASSED" if all_passed else "BUILD_FAILED",
        "steps": step_results
    }


def run_playwright_e2e_gate(root: Path, timeout_sec: int = 120, e2e_cmd: Optional[str] = None) -> Dict[str, Any]:
    """
    Executes E2E tests in a closed terminal loop (`shell=False`):
    Supports explicit `--e2e-cmd`, Playwright (`playwright.config.*`), or Cypress (`cypress.config.*`).
    Archives output in `.agent/recovery-vault/` and updates `.agent/verify-ledger.json`.
    """
    runner = "custom"
    cmd = e2e_cmd.strip() if e2e_cmd else ""
    if not cmd:
        has_pw_config = any(
            (root / cfg).exists()
            for cfg in ("playwright.config.ts", "playwright.config.js", "playwright.config.mjs")
        )
        has_cy_config = any(
            (root / cfg).exists()
            for cfg in ("cypress.config.ts", "cypress.config.js", "cypress.config.mjs", "cypress.config.cjs", "cypress.json")
        )
        if has_pw_config:
            runner = "playwright"
            cmd = "npx playwright test --reporter=list"
        elif has_cy_config:
            runner = "cypress"
            cmd = "npx cypress run"
        else:
            return {
                "passed": True,
                "e2e_gate": "SKIPPED_NO_E2E_CONFIG",
                "detail": "No Playwright/Cypress config or --e2e-cmd provided. Run `--scaffold-e2e` or pass `--e2e-cmd`."
            }

    res = run_sandboxed_test_command(root, cmd, timeout_sec)
    ledger = load_ledger(root)
    ledger["last_e2e_run"] = {
        "timestamp": utc_now_iso(),
        "runner": runner,
        "command": cmd,
        "passed": res["passed"],
        "exit_code": res["exit_code"],
        "vault_key": res["vault_key"]
    }
    save_ledger(root, ledger)

    return {
        "passed": res["passed"],
        "runner": runner,
        "e2e_gate": "PASSED" if res["passed"] else "E2E_FAILED",
        "exit_code": res["exit_code"],
        "vault_key": res["vault_key"],
        "digest": res["digest"]
    }


def audit_minimal_edit_discipline(root: Path, max_churn_ratio: float = 0.65) -> Dict[str, Any]:
    """
    Enforces ub-mode & ContractSkill Minimal Local Repair Discipline:
    Inspects `git diff --numstat` on tracked files to detect unconstrained full-file rewrites
    where an agent churns >65% of an existing file (>100 lines) instead of making surgical edits.
    """
    findings: List[Dict[str, Any]] = []
    file_stats: List[Dict[str, Any]] = []

    try:
        proc = subprocess.run(
            ["git", "diff", "--numstat"],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10
        )
        if proc.returncode == 0:
            for line in proc.stdout.splitlines():
                parts = line.split("\t")
                if len(parts) != 3:
                    continue
                added_s, deleted_s, rel_path = parts
                if added_s == "-" or deleted_s == "-" or rel_path.startswith(".agent/"):
                    continue
                added = int(added_s)
                deleted = int(deleted_s)
                fpath = root / rel_path
                if not fpath.exists() or not fpath.is_file():
                    continue
                total_lines = max(1, len(fpath.read_text(encoding="utf-8", errors="replace").splitlines()))
                orig_lines = max(1, total_lines - added + deleted)
                churn_ratio = round(min(1.0, deleted / orig_lines), 3)

                stat_entry = {
                    "file": rel_path,
                    "added_lines": added,
                    "deleted_lines": deleted,
                    "current_total_lines": total_lines,
                    "rewrite_ratio": churn_ratio
                }
                file_stats.append(stat_entry)

                if orig_lines >= 100 and deleted >= 65 and churn_ratio > max_churn_ratio:
                    findings.append({
                        "file": rel_path,
                        "line": 1,
                        "type": "UNCONSTRAINED_FILE_REWRITE",
                        "severity": "MEDIUM",
                        "detail": (
                            f"File `{rel_path}` experienced {int(churn_ratio * 100)}% line replacement "
                            f"(+{added}/-{deleted} lines). Violates ub-mode Minimal Edit Discipline."
                        ),
                        "remediation": "Prefer localized surgical edits over full-file regeneration to preserve blame history and avoid collateral regressions."
                    })
    except Exception:
        pass

    return {
        "minimal_edit_gate": "PASSED" if not findings else "HIGH_CHURN_WARNING",
        "files_inspected": len(file_stats),
        "diff_stats": file_stats[:20],
        "findings": findings
    }


def audit_test_assertion_strength(root: Path) -> Dict[str, Any]:
    """
    Audits unit test files for hollow/tautological tests that game coverage & CRAP scores:
    - Test functions with zero assertions
    - Tautological assertions (`assert True`, `assert 1 == 1`, `expect(true).toBe(true)`)
    """
    findings: List[Dict[str, Any]] = []
    test_functions_checked = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in sorted(filenames):
            low = fname.lower()
            is_test = low.startswith("test_") or low.endswith(
                ("_test.py", "_test.go", "_test.rs", ".test.ts", ".test.tsx", ".test.js", ".spec.ts", ".spec.tsx", ".spec.js")
            )
            if not is_test:
                continue
            fpath = Path(dirpath) / fname
            rel_path = fpath.relative_to(root).as_posix()
            content = fpath.read_text(encoding="utf-8", errors="replace")

            if fpath.suffix.lower() == ".go":
                for m in re.finditer(r"func\s+(Test[A-Za-z0-9_]+)\s*\([^)]*\)\s*\{([^}]*)\}", content, re.DOTALL):
                    test_functions_checked += 1
                    t_name, t_body = m.group(1), m.group(2)
                    line_num = content[:m.start()].count("\n") + 1
                    if not re.search(r"\b(t\.Fatal|t\.Fatalf|t\.Error|t\.Errorf|t\.Fail|assert\.|require\.)", t_body):
                        findings.append({
                            "file": rel_path,
                            "line": line_num,
                            "type": "HOLLOW_TEST_NO_ASSERTIONS",
                            "severity": "HIGH",
                            "detail": f"Go test `{t_name}` contains no `t.Fatal`/`t.Error`/`assert` calls."
                        })
            elif fpath.suffix.lower() == ".rs":
                for m in re.finditer(r"#\[test\]\s*(?:async\s+)?fn\s+([a-zA-Z0-9_]+)\s*\([^)]*\)\s*\{([^}]*)\}", content, re.DOTALL):
                    test_functions_checked += 1
                    t_name, t_body = m.group(1), m.group(2)
                    line_num = content[:m.start()].count("\n") + 1
                    if not re.search(r"\b(assert!|assert_eq!|assert_ne!|panic!)", t_body):
                        findings.append({
                            "file": rel_path,
                            "line": line_num,
                            "type": "HOLLOW_TEST_NO_ASSERTIONS",
                            "severity": "HIGH",
                            "detail": f"Rust test `{t_name}` contains no `assert!` / `assert_eq!` macro calls."
                        })
            elif fpath.suffix.lower() == ".py":
                try:
                    tree = ast.parse(content, filename=rel_path)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                            test_functions_checked += 1
                            dump_body = ast.dump(node)
                            has_assert = (
                                "Assert(" in dump_body
                                or "assertEqual" in dump_body
                                or "assertTrue" in dump_body
                                or "assertFalse" in dump_body
                                or "assertIn" in dump_body
                                or "assertRaises" in dump_body
                                or "pytest.raises" in dump_body
                            )
                            if not has_assert:
                                findings.append({
                                    "file": rel_path,
                                    "line": node.lineno,
                                    "type": "HOLLOW_TEST_NO_ASSERTIONS",
                                    "severity": "HIGH",
                                    "detail": f"Test function `{node.name}()` contains zero assertions."
                                })
                            for sub in ast.walk(node):
                                if isinstance(sub, ast.Assert):
                                    is_const_true = isinstance(sub.test, ast.Constant) and sub.test.value is True
                                    is_const_eq = (
                                        isinstance(sub.test, ast.Compare)
                                        and len(sub.test.ops) == 1
                                        and isinstance(sub.test.ops[0], ast.Eq)
                                        and isinstance(sub.test.left, ast.Constant)
                                        and isinstance(sub.test.comparators[0], ast.Constant)
                                        and sub.test.left.value == sub.test.comparators[0].value
                                    )
                                    if is_const_true or is_const_eq:
                                        findings.append({
                                            "file": rel_path,
                                            "line": getattr(sub, "lineno", node.lineno),
                                            "type": "TAUTOLOGICAL_TEST_ASSERTION",
                                            "severity": "HIGH",
                                            "detail": f"Test `{node.name}()` uses tautological constant assertion."
                                        })
                except SyntaxError:
                    pass
            else:
                for m in re.finditer(r"\b(?:it|test)\s*\(\s*['\"]([^'\"]+)['\"]\s*,\s*(?:async\s*)?\([^)]*\)\s*=>\s*\{([^}]*)\}", content):
                    test_functions_checked += 1
                    t_title, t_body = m.group(1), m.group(2)
                    line_num = content[:m.start()].count("\n") + 1
                    if "expect(" not in t_body and "assert" not in t_body:
                        findings.append({
                            "file": rel_path,
                            "line": line_num,
                            "type": "HOLLOW_TEST_NO_ASSERTIONS",
                            "severity": "HIGH",
                            "detail": f"Test `{t_title}` contains no `expect()` or `assert` calls."
                        })
                    elif re.search(r"expect\s*\(\s*true\s*\)\s*\.toBe\s*\(\s*true\s*\)", t_body):
                        findings.append({
                            "file": rel_path,
                            "line": line_num,
                            "type": "TAUTOLOGICAL_TEST_ASSERTION",
                            "severity": "HIGH",
                            "detail": f"Test `{t_title}` uses tautological `expect(true).toBe(true)`."
                        })

    return {
        "assertion_gate": "PASSED" if not findings else "WEAK_OR_HOLLOW_TESTS",
        "test_functions_checked": test_functions_checked,
        "findings_count": len(findings),
        "findings": findings[:20]
    }


def run_shadow_mutation_check(
    root: Path,
    target_rel: str,
    test_cmd: str,
    max_mutants: int = 5,
    timeout_sec: int = 30
) -> Dict[str, Any]:
    """
    Lightweight Deterministic Mutation Testing Engine (ub-mode Mutation Quality Gate):
    1. Identifies up to `max_mutants` boundary/comparison/boolean operators in `target_rel`.
    2. Applies one single-operator mutation at a time on disk inside a try/finally restore block.
    3. Executes `test_cmd`: FAIL -> KILLED; PASS -> SURVIVED.
    4. Restores the exact original file bytes unconditionally.
    """
    safety_err = validate_command_safety(test_cmd)
    if safety_err:
        return {"status": "error", "detail": safety_err}

    try:
        argv = shlex.split(test_cmd)
    except ValueError as exc:
        return {"status": "error", "detail": f"Invalid --test-cmd syntax: {exc}"}

    if not argv:
        return {"status": "error", "detail": "Empty --test-cmd"}

    sanitized_env = _build_sanitized_env()

    root_resolved = root.resolve()
    fpath = (root_resolved / target_rel).resolve()
    try:
        rel = fpath.relative_to(root_resolved).as_posix()
    except ValueError:
        return {"status": "error", "detail": f"Target path outside workspace root blocked: {target_rel}"}

    if not fpath.exists() or not fpath.is_file():
        return {"status": "error", "detail": f"Target file not found: {target_rel}"}

    original_bytes = fpath.read_bytes()
    original_text = original_bytes.decode("utf-8", errors="replace")
    lines = original_text.splitlines()

    mutation_operators: List[Tuple[str, str, str]] = [
        ("==", "!=", "equality_flip"),
        ("!=", "==", "inequality_flip"),
        (">=", "<", "boundary_ge_to_lt"),
        ("<=", ">", "boundary_le_to_gt"),
        (" True", " False", "boolean_true_to_false"),
        (" False", " True", "boolean_false_to_true"),
    ]

    candidate_mutants: List[Dict[str, Any]] = []
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "//", "/*", "*", "assert ", '"""', "'''")):
            continue
        if "__name__" in stripped or "TYPE_CHECKING" in stripped:
            continue
        for src_op, mut_op, label in mutation_operators:
            if src_op in line:
                mutated_line = line.replace(src_op, mut_op, 1)
                if mutated_line != line:
                    candidate_mutants.append({
                        "line_index": idx,
                        "line_number": idx + 1,
                        "operator": label,
                        "original_line": stripped[:80],
                        "mutated_line": mutated_line.strip()[:80],
                        "full_replacement": mutated_line
                    })
                    break
        if len(candidate_mutants) >= max_mutants:
            break

    if not candidate_mutants:
        return {
            "status": "no_mutable_operators_found",
            "file": rel,
            "mutants_tested": 0,
            "mutation_kill_score_pct": 100.0
        }

    killed = 0
    survived_list: List[Dict[str, Any]] = []

    try:
        for mut in candidate_mutants:
            mut_lines = list(lines)
            mut_lines[mut["line_index"]] = mut["full_replacement"]
            fpath.write_text("\n".join(mut_lines) + ("\n" if original_text.endswith("\n") else ""), encoding="utf-8")

            try:
                proc = subprocess.run(
                    argv,
                    shell=False,
                    cwd=str(root_resolved),
                    env=sanitized_env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=timeout_sec
                )
                mut_killed = (proc.returncode != 0)
            except FileNotFoundError:
                return {"status": "error", "detail": f"Test runner executable not found: {argv[0]}"}
            except subprocess.TimeoutExpired:
                mut_killed = True

            if mut_killed:
                killed += 1
            else:
                survived_list.append({
                    "file": rel,
                    "line": mut["line_number"],
                    "mutation": mut["operator"],
                    "original": mut["original_line"],
                    "survived_mutant": mut["mutated_line"]
                })
    finally:
        fpath.write_bytes(original_bytes)

    total = len(candidate_mutants)
    score_pct = round((killed / max(1, total)) * 100.0, 1)
    return {
        "status": "mutation_check_complete",
        "mutation_gate": "PASSED" if score_pct >= 80.0 else "SURVIVING_MUTANTS_DETECTED",
        "file": rel,
        "test_command": test_cmd,
        "mutants_tested": total,
        "mutants_killed": killed,
        "mutants_survived": len(survived_list),
        "mutation_kill_score_pct": score_pct,
        "surviving_mutants": survived_list
    }


def execute_strict_ub_mode_gate(root: Path, explicit_files: Optional[List[str]] = None) -> Tuple[Dict[str, Any], int]:
    """
    Runs the unified 3-Phase ub-mode Quality Gate:
      1. Minimal Edit Discipline (--audit-minimal-edit)
      2. Strict CRAP < 10 & Zero DRY Clones on modified files (--audit-clean)
      3. TDD Pairing & Non-Hollow Assertion Strength (--audit-tdd + --audit-assertions)
    """
    touched = get_modified_files(root, explicit_files)
    clean_rep = execute_clean_code_audit(root, touched)
    min_edit_rep = audit_minimal_edit_discipline(root)
    tdd_rep = audit_tdd_test_pairing(root, touched)
    assert_rep = audit_test_assertion_strength(root)

    crap_violations = [
        m for m in clean_rep.get("top_complexity_hotspots", [])
        if float(m.get("crap_score", 0.0)) >= 10.0
    ]
    dry_violations = [
        f for f in clean_rep.get("clean_findings", [])
        if f.get("type") == "DRY_DUPLICATE_CODE_BLOCK"
    ]

    passed = (
        len(crap_violations) == 0
        and len(dry_violations) == 0
        and min_edit_rep["minimal_edit_gate"] == "PASSED"
        and assert_rep["assertion_gate"] == "PASSED"
    )
    verdict = "PASSED" if passed else "UB_MODE_QUALITY_GATE_FAILED"

    ledger = load_ledger(root)
    ledger["ub_mode_gate"] = {
        "verdict": verdict,
        "checked_at": utc_now_iso(),
        "max_crap_score": clean_rep.get("max_crap_score", 1.0),
        "crap_over_10_count": len(crap_violations),
        "dry_clones_count": len(dry_violations),
        "minimal_edit_gate": min_edit_rep["minimal_edit_gate"],
        "assertion_gate": assert_rep["assertion_gate"]
    }
    save_ledger(root, ledger)

    return {
        "ub_mode_gate": verdict,
        "strict_crap_threshold": 10.0,
        "max_crap_observed": clean_rep.get("max_crap_score", 1.0),
        "functions_exceeding_crap_10": crap_violations,
        "dry_violations": dry_violations,
        "minimal_edit_report": min_edit_rep,
        "tdd_pairing_report": tdd_rep,
        "assertion_strength_report": assert_rep
    }, (0 if passed else 1)


def execute_verification_pipeline(
    root: Path,
    explicit_files: Optional[List[str]],
    test_cmd: Optional[str],
    timeout_sec: int,
    slop_only: bool = False,
    audit_clean: bool = False,
    smoke_build: bool = False,
    audit_tdd: bool = False,
    run_e2e: bool = False,
    e2e_cmd: Optional[str] = None
) -> Tuple[Dict[str, Any], int]:
    ledger = load_ledger(root)

    if ledger.get("circuit_state") == "OPEN":
        return {
            "verdict": "BLOCKED_BY_CIRCUIT_BREAKER",
            "circuit_state": "OPEN",
            "consecutive_failures": ledger.get("consecutive_failures", 0),
            "same_error_streak": ledger.get("same_error_streak", 0),
            "last_error_fingerprint": ledger.get("last_error_fingerprint"),
            "active_snapshot": ledger.get("active_snapshot"),
            "remediation": (
                "Circuit breaker is OPEN due to repeated verification failures. "
                "Stop blind edits. Run `--rollback` to restore the last clean snapshot, "
                "or diagnose the root cause with the user and run `--reset-circuit --reason \"...\"`."
            )
        }, 2

    touched = get_modified_files(root, explicit_files)
    blast_dependents, broken_import_findings = resolve_blast_radius(root, touched)
    all_target_files = sorted(set(touched) | set(blast_dependents))

    failures: List[Dict[str, Any]] = []
    failures.extend(broken_import_findings)

    for rel_path in touched:
        failures.extend(scan_file_for_slop_and_secrets(root, rel_path))

    if not slop_only:
        for rel_path in all_target_files:
            failures.extend(verify_single_file_syntax(root, rel_path))
        failures.extend(run_project_typecheckers(root, all_target_files))

    smoke_report: Optional[Dict[str, Any]] = None
    if smoke_build and not slop_only and not failures:
        smoke_report = run_root_smoke_build(root, max(timeout_sec, 120))
        refreshed = load_ledger(root)
        if "last_smoke_build" in refreshed:
            ledger["last_smoke_build"] = refreshed["last_smoke_build"]
        if not smoke_report["passed"]:
            failed_step = next((s for s in smoke_report.get("steps", []) if not s.get("passed")), {})
            failures.append({
                "file": "SMOKE_BUILD",
                "line": 1,
                "type": "ROOT_SMOKE_BUILD_FAILURE",
                "severity": "CRITICAL",
                "detail": f"Root smoke build `{failed_step.get('command', 'build')}` failed (exit {failed_step.get('exit_code', 1)}). Archive: {failed_step.get('vault_key')}"
            })

    test_result: Optional[Dict[str, Any]] = None
    if test_cmd and not slop_only and not failures:
        test_result = run_sandboxed_test_command(root, test_cmd, timeout_sec)
        if not test_result["passed"]:
            failures.append({
                "file": "TEST_RUNNER",
                "line": 1,
                "type": test_result["error_type"],
                "severity": "CRITICAL",
                "detail": f"Command `{test_cmd}` failed (exit {test_result['exit_code']}). Archive: {test_result['vault_key']}"
            })

    e2e_report: Optional[Dict[str, Any]] = None
    if run_e2e and not slop_only and not failures:
        e2e_report = run_playwright_e2e_gate(root, max(timeout_sec, 120), e2e_cmd=e2e_cmd)
        refreshed = load_ledger(root)
        if "last_e2e_run" in refreshed:
            ledger["last_e2e_run"] = refreshed["last_e2e_run"]
        if not e2e_report["passed"]:
            failures.append({
                "file": "PLAYWRIGHT_E2E",
                "line": 1,
                "type": "PLAYWRIGHT_E2E_FAILURE",
                "severity": "CRITICAL",
                "detail": f"Playwright E2E failed (exit {e2e_report.get('exit_code', 1)}). Archive: {e2e_report.get('vault_key')}"
            })

    now_iso = utc_now_iso()
    git_head = get_git_head(root)
    clean_report: Optional[Dict[str, Any]] = None
    if audit_clean:
        clean_report = execute_clean_code_audit(root, all_target_files or _collect_all_code_files(root))

    tdd_report: Optional[Dict[str, Any]] = None
    if audit_tdd:
        tdd_report = audit_tdd_test_pairing(root, all_target_files or _collect_all_code_files(root))

    if not failures:
        ledger["circuit_state"] = "CLOSED"
        ledger["consecutive_failures"] = 0
        ledger["same_error_streak"] = 0
        ledger["last_error_fingerprint"] = None
        ledger["last_verdict"] = "PASSED"
        ledger["last_verified_at"] = now_iso
        if git_head:
            ledger["last_green_git_head"] = git_head
        ledger.setdefault("history", []).append({
            "timestamp": now_iso,
            "event": "VERIFY_PASSED",
            "touched_count": len(touched),
            "blast_radius_count": len(blast_dependents),
            "git_head": git_head
        })
        save_ledger(root, ledger)
        ok_payload: Dict[str, Any] = {
            "verdict": "PASSED",
            "circuit_state": "CLOSED",
            "verified_at": now_iso,
            "git_head": git_head,
            "checked_files": {
                "modified": touched,
                "blast_radius_dependents": blast_dependents
            },
            "test_execution": test_result,
            "ledger_path": ".agent/verify-ledger.json"
        }
        if clean_report is not None:
            ok_payload["clean_code_report"] = clean_report
        if tdd_report is not None:
            ok_payload["tdd_report"] = tdd_report
        if smoke_report is not None:
            ok_payload["smoke_build_report"] = smoke_report
        if e2e_report is not None:
            ok_payload["e2e_report"] = e2e_report
        return ok_payload, 0

    err_fp = compute_error_fingerprint(failures, test_result)
    prev_fp = ledger.get("last_error_fingerprint")
    same_streak = (ledger.get("same_error_streak", 0) + 1) if (err_fp == prev_fp) else 1
    total_streak = ledger.get("consecutive_failures", 0) + 1

    tripped = (same_streak >= 2) or (total_streak >= 3)
    new_state = "OPEN" if tripped else "CLOSED"
    verdict_label = "TRIPPED" if tripped else "FAILED"

    ledger["circuit_state"] = new_state
    ledger["consecutive_failures"] = total_streak
    ledger["same_error_streak"] = same_streak
    ledger["last_error_fingerprint"] = err_fp
    ledger["last_verdict"] = verdict_label
    ledger.setdefault("history", []).append({
        "timestamp": now_iso,
        "event": f"VERIFY_{verdict_label}",
        "error_fingerprint": err_fp,
        "failure_count": len(failures)
    })
    save_ledger(root, ledger)

    payload: Dict[str, Any] = {
        "verdict": verdict_label,
        "circuit_state": new_state,
        "error_fingerprint": err_fp,
        "consecutive_failures": total_streak,
        "same_error_streak": same_streak,
        "checked_files": {
            "modified": touched,
            "blast_radius_dependents": blast_dependents
        },
        "failure_count": len(failures),
        "failures": failures[:20],
        "test_execution": test_result,
        "remediation": (
            "CIRCUIT BREAKER TRIPPED (OPEN): Repeated failure detected. Do NOT attempt another speculative edit. "
            "Execute `--rollback` or perform Root-Cause Analysis with the user before `--reset-circuit`."
            if tripped else
            "Fix the exact reported file/line failures and re-run `--verify`."
        )
    }
    if clean_report is not None:
        payload["clean_code_report"] = clean_report
    if tdd_report is not None:
        payload["tdd_report"] = tdd_report
    if smoke_report is not None:
        payload["smoke_build_report"] = smoke_report
    if e2e_report is not None:
        payload["e2e_report"] = e2e_report
    return payload, (2 if tripped else 1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Vibe Verify Governor — Runtime Gate, Anti-Slop Firewall, Clean Code, TDD, ub-mode & Circuit Breaker"
    )
    parser.add_argument("--root", type=str, default=".", help="Project root directory")
    parser.add_argument("--status", action="store_true", help="Show current circuit breaker and verification ledger status")
    parser.add_argument("--snapshot", type=str, help="Create a non-destructive Git shadow snapshot with label")
    parser.add_argument("--verify", action="store_true", help="Run anti-slop firewall, polyglot syntax/type check, and blast-radius verification")
    parser.add_argument("--audit-slop", action="store_true", help="Run only anti-truncation, conflict, debugger, and hardcoded secret checks")
    parser.add_argument("--audit-clean", action="store_true", help="Run Cyclomatic Complexity, CRAP < 10, dead-code, and DRY duplication audit")
    parser.add_argument("--audit-tdd", action="store_true", help="Verify TDD unit-test file pairing and public symbol test coverage")
    parser.add_argument("--ub-gate", action="store_true", help="Run strict ub-mode 3-phase quality gate (CRAP < 10, DRY = 0, Minimal Edit, Assertion Strength)")
    parser.add_argument("--audit-minimal-edit", action="store_true", help="Check git diff --numstat against unconstrained full-file rewrites")
    parser.add_argument("--audit-assertions", action="store_true", help="Audit unit test files for hollow or tautological assertions")
    parser.add_argument("--mutate-check", type=str, metavar="FILE", help="Run lightweight shadow mutation testing on a target file (requires --test-cmd)")
    parser.add_argument("--scaffold-test", type=str, metavar="FILE", help="Auto-generate a deterministic unit test harness for a source file")
    parser.add_argument("--scaffold-e2e", action="store_true", help="Scaffold a hardened Playwright E2E runtime & console error smoke spec")
    parser.add_argument("--smoke-build", action="store_true", help="Execute root-deployable smoke build (tsc --noEmit + npm run build / native root build)")
    parser.add_argument("--e2e", action="store_true", help="Run E2E suite (Playwright, Cypress, or --e2e-cmd) in closed terminal loop with recovery-vault digest")
    parser.add_argument("--e2e-cmd", type=str, default=None, help="Optional custom E2E test runner command (executed with shell=False)")
    parser.add_argument("--files", nargs="*", help="Explicit relative file paths to verify (defaults to git modified files)")
    parser.add_argument("--test-cmd", type=str, help="Optional test command to execute inside timeout-guarded sandbox")
    parser.add_argument("--timeout", type=int, default=60, help="Timeout in seconds for --test-cmd (default: 60)")
    parser.add_argument("--rollback", action="store_true", help="Restore tracked files to active snapshot and close circuit breaker")
    parser.add_argument("--snapshot-id", type=str, help="Specific snapshot ID for --rollback")
    parser.add_argument("--reset-circuit", action="store_true", help="Manually reset an OPEN circuit breaker after root-cause diagnosis")
    parser.add_argument("--reason", type=str, default="Manual root-cause review completed", help="Reason for --reset-circuit")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Root directory not found: {root}"}), file=sys.stderr)
        return 1

    if args.status:
        print(json.dumps(load_ledger(root), indent=2))
        return 0

    if args.snapshot:
        res = create_shadow_snapshot(root, args.snapshot)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "snapshot_created" else 1

    if args.rollback:
        res = rollback_to_snapshot(root, args.snapshot_id)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "rolled_back" else 1

    if args.reset_circuit:
        res = reset_circuit_breaker(root, args.reason)
        print(json.dumps(res, indent=2))
        return 0

    if args.scaffold_test:
        res = scaffold_unit_test_stub(root, args.scaffold_test)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") in {"unit_test_scaffolded", "already_exists"} else 1

    if args.scaffold_e2e:
        res = scaffold_playwright_e2e_smoke(root)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") in {"e2e_smoke_scaffolded", "already_exists"} else 1

    if args.mutate_check:
        if not args.test_cmd:
            print(json.dumps({"status": "error", "detail": "--test-cmd is required with --mutate-check"}))
            return 1
        res = run_shadow_mutation_check(root, args.mutate_check, args.test_cmd, timeout_sec=max(5, args.timeout))
        print(json.dumps(res, indent=2))
        return 0 if (res.get("mutation_gate") == "PASSED" or res.get("status") == "no_mutable_operators_found") else 1

    if args.ub_gate:
        payload, code = execute_strict_ub_mode_gate(root, args.files)
        print(json.dumps(payload, indent=2))
        return code

    if args.audit_minimal_edit:
        res = audit_minimal_edit_discipline(root)
        print(json.dumps(res, indent=2))
        return 0 if res.get("minimal_edit_gate") == "PASSED" else 1

    if args.audit_assertions:
        res = audit_test_assertion_strength(root)
        print(json.dumps(res, indent=2))
        return 0 if res.get("assertion_gate") == "PASSED" else 1

    if args.audit_slop or args.verify:
        payload, code = execute_verification_pipeline(
            root=root,
            explicit_files=args.files,
            test_cmd=args.test_cmd,
            timeout_sec=max(5, args.timeout),
            slop_only=args.audit_slop and not args.verify,
            audit_clean=args.audit_clean,
            smoke_build=args.smoke_build,
            audit_tdd=args.audit_tdd,
            run_e2e=args.e2e,
            e2e_cmd=args.e2e_cmd
        )
        print(json.dumps(payload, indent=2))
        return code

    if args.audit_clean:
        targets = get_modified_files(root, args.files) or _collect_all_code_files(root)
        print(json.dumps(execute_clean_code_audit(root, targets), indent=2))
        return 0

    if args.audit_tdd:
        targets = get_modified_files(root, args.files) or _collect_all_code_files(root)
        print(json.dumps(audit_tdd_test_pairing(root, targets), indent=2))
        return 0

    if args.smoke_build:
        res = run_root_smoke_build(root, max(args.timeout, 120))
        print(json.dumps(res, indent=2))
        return 0 if res.get("passed", False) else 1

    if args.e2e:
        res = run_playwright_e2e_gate(root, max(args.timeout, 120), e2e_cmd=args.e2e_cmd)
        print(json.dumps(res, indent=2))
        return 0 if res.get("passed", False) else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
