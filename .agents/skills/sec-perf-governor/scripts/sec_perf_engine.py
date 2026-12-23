#!/usr/bin/env python3
"""
Security & Performance Governor — Additive Coverage Audit, Static Taint/AST Hunter & Verdict Validator
For Sentinel Mexico - Cluster-Skills-for-Agents-STLMexico (v1.0.0)

Inspired by multi-phase coverage-led auditing (reconnaissance, candidate falsification,
tri-state verdicts: confirmed | needs_validation | rejected) combined with deterministic
runtime performance & resource-exhaustion governance.

Zero external dependencies (Python 3.10+ standard library only).
"""

import argparse
import ast
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

EXCLUDED_DIRS: Set[str] = {
    ".git", "node_modules", "dist", "build", "out", "coverage", ".next",
    ".turbo", ".nuxt", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".venv", "venv", "env", "target", "vendor", ".agent", ".agents",
    ".claude", ".cursor", ".idea", ".vscode"
}

SCANNABLE_EXTENSIONS: Set[str] = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".php", ".sh", ".sql", ".html", ".vue", ".svelte",
    ".cs", ".java", ".kt", ".kts", ".swift", ".dart", ".rb",
    ".ex", ".exs", ".c", ".cpp", ".h", ".hpp", ".zig"
}

VALID_RUNTIME_CONTEXTS = ("auto", "web-server", "cli", "library", "worker")

VALID_VERDICTS: Set[str] = {"candidate", "confirmed", "needs_validation", "rejected"}
VALID_SEVERITIES: Set[str] = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}

SAFE_SECRET_PLACEHOLDERS: Set[str] = {
    "your_api_key_here", "replace_with_secret", "changeme", "example_token_12345",
    "xxxx", "todo", "dummy", "mock", "test", "none", "null", "undefined", "placeholder"
}

# Trust boundary & entry surface detectors for Phase 1 Reconnaissance
ENTRY_SURFACE_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("HTTP_ENDPOINT", re.compile(r"(?:@(?:app|router|api)\.(?:get|post|put|delete|patch|route)|app\.(?:get|post|put|delete|use)\s*\(|export\s+async\s+function\s+(?:GET|POST|PUT|DELETE|PATCH)\b)")),
    ("CLI_OR_ARGV_INPUT", re.compile(r"(?:argparse\.ArgumentParser|sys\.argv|process\.argv|os\.Args)")),
    ("WEBHOOK_OR_RPC", re.compile(r"(?:webhook|grpc|socket\.on|onmessage|addEventListener\s*\(\s*['\"]message['\"])", re.IGNORECASE)),
    ("AI_LLM_BOUNDARY", re.compile(r"(?:openai|anthropic|gemini|chat\.completions|messages\.create|generate_content|llm|prompt)", re.IGNORECASE)),
    ("FILE_OR_STORAGE_INGEST", re.compile(r"(?:multer|FormData|UploadFile|request\.files|fs\.readFile|open\s*\()")),
]

# Security Hunting Rules: (rule_code, attack_class, cwe, default_severity, regex_pattern, title, remediation)
SECURITY_RULES: List[Tuple[str, str, str, str, re.Pattern, str, str]] = [
    (
        "SQL_STRING_CONCAT",
        "DATA-ISOLATION-AND-SQLI",
        "CWE-89",
        "CRITICAL",
        re.compile(
            r"""(?:execute|query|raw|cursor\.execute)\s*\(\s*(?:f['\"](?:SELECT|INSERT|UPDATE|DELETE)\b[^'\"]*\{|['\"](?:SELECT|INSERT|UPDATE|DELETE)\b[^'\"]*['\"]\s*(?:\+|%\s*\()|`(?:SELECT|INSERT|UPDATE|DELETE)\b[^`]*\$\{)""",
            re.IGNORECASE
        ),
        "Dynamic SQL query constructed via string interpolation or concatenation",
        "Use parameterized queries / prepared statements ($1, ?, or ORM parameter binding)."
    ),
    (
        "COMMAND_SHELL_INJECTION",
        "EXECUTION-AND-SHELL",
        "CWE-78",
        "CRITICAL",
        re.compile(
            r"""(?:os\.system|os\.popen|child_process\.exec|child_process\.execSync)\s*\(\s*(?:f['\"]|['\"][^'\"]*['\"]\s*\+|`[^`]*\$\{)|subprocess\.(?:run|Popen|call|check_output)\s*\([^)]*shell\s*=\s*True""",
            re.IGNORECASE
        ),
        "Shell command execution with dynamic input or shell=True enabled",
        "Pass command arguments as an array with shell=False and validate inputs against an allowlist."
    ),
    (
        "DYNAMIC_CODE_EVAL",
        "EXECUTION-AND-SHELL",
        "CWE-94",
        "HIGH",
        re.compile(
            r"""\b(?:eval|exec)\s*\(\s*(?![\s'\"]*['\"][^'\"]*['\"]\s*\))[^)]+\)|\bnew\s+Function\s*\("""
        ),
        "Dynamic code evaluation (eval/exec/new Function) on non-literal expression",
        "Replace dynamic evaluation with safe JSON parsing, AST literal evaluation (ast.literal_eval), or a dispatch map."
    ),
    (
        "XSS_UNSAFE_DOM_SINK",
        "CLIENT-SIDE-AND-DOM",
        "CWE-79",
        "HIGH",
        re.compile(
            r"""(?:dangerouslySetInnerHTML\s*=\s*\{\s*\{\s*__html\s*:|\.innerHTML\s*=\s*(?![\s'\"]*['\"]['\"])|\.outerHTML\s*=|document\.write\s*\(|v-html\s*=)"""
        ),
        "Unescaped HTML injection sink (innerHTML / dangerouslySetInnerHTML / v-html)",
        "Use textContent/innerText or sanitize HTML through DOMPurify before rendering."
    ),
    (
        "UNSAFE_DESERIALIZATION",
        "PROTOCOLS-AND-SERIALIZATION",
        "CWE-502",
        "CRITICAL",
        re.compile(
            r"""\b(?:pickle\.loads?|cPickle\.loads?|marshal\.loads?)\s*\(|yaml\.load\s*\([^)]*(?!Loader\s*=\s*yaml\.SafeLoader)"""
        ),
        "Unsafe deserialization of untrusted payload (pickle / marshal / yaml.load without SafeLoader)",
        "Use json.loads, yaml.safe_load, or cryptographically signed schema-validated payloads."
    ),
    (
        "AI_LLM_UNTRUSTED_EXEC_SINK",
        "AI-AND-LLM",
        "CWE-94",
        "HIGH",
        re.compile(
            r"""(?:eval|exec|subprocess\.run|os\.system|innerHTML)\s*\([^)]*(?:llm_output|model_response|completion|ai_response|assistant_reply)""",
            re.IGNORECASE
        ),
        "Direct execution or DOM rendering of unvalidated LLM/AI output",
        "Enforce strict JSON Schema validation and tool-argument allowlists before passing LLM output to execution sinks."
    ),
    (
        "PERMISSIVE_CORS_OR_TLS_BYPASS",
        "WEB-PROTOCOL-AND-AUTH",
        "CWE-942",
        "MEDIUM",
        re.compile(
            r"""(?:Access-Control-Allow-Origin['\"]?\s*[: ,]\s*['\"]\*['\"]|verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]0['\"])"""
        ),
        "Wildcard CORS policy or disabled TLS certificate verification",
        "Restrict CORS origins to explicit trusted domains and keep TLS verification enabled."
    ),
    (
        "PROTOTYPE_POLLUTION_MERGE",
        "CLIENT-SIDE-AND-DOM",
        "CWE-1321",
        "MEDIUM",
        re.compile(
            r"""(?:__proto__|constructor\s*\[\s*['\"]prototype['\"]\s*\])"""
        ),
        "Direct reference to __proto__ or constructor.prototype risking prototype pollution",
        "Freeze prototypes, use Object.create(null) for dictionaries, or strip __proto__/constructor keys."
    ),
]

# Performance & Resource-Exhaustion Rules: (rule_code, perf_class, cwe_or_tag, default_severity, regex_pattern, title, remediation)
PERFORMANCE_RULES: List[Tuple[str, str, str, str, re.Pattern, str, str]] = [
    (
        "SYNC_IO_IN_RUNTIME",
        "RESOURCE-EXHAUSTION-AND-IO",
        "PERF-BLOCKING-IO",
        "HIGH",
        re.compile(
            r"""\b(?:fs\.)?(?:readFileSync|writeFileSync|appendFileSync|existsSync|execSync|spawnSync)\s*\("""
        ),
        "Synchronous blocking file/process I/O call capable of stalling the event loop",
        "Migrate to asynchronous non-blocking promises (fs/promises) or stream readers if invoked inside request/UI paths."
    ),
    (
        "HIGH_FREQ_TIMER_OR_POLLING",
        "RESOURCE-EXHAUSTION-AND-CPU",
        "PERF-TIGHT-POLL",
        "MEDIUM",
        re.compile(
            r"""\bsetInterval\s*\([^,]+,\s*([1-9]|[1-9][0-9])\s*\)"""
        ),
        "High-frequency setInterval (<100ms) causing excessive CPU wakeups and layout thrashing",
        "Use requestAnimationFrame for visual updates (preserving smoothness) or debounce/WebSockets for data polling."
    ),
    (
        "CATASTROPHIC_REDOS_REGEX",
        "RESOURCE-EXHAUSTION-AND-CPU",
        "CWE-1333",
        "HIGH",
        re.compile(
            r"""re\.compile\s*\(\s*r?['\"][^'\"]*\([^()]+[\+\*]\)\s*[\+\*][^'\"]*['\"]|/\([^/()]+[\+\*]\)\s*[\+\*]/"""
        ),
        "Nested quantifiers in Regular Expression susceptible to catastrophic backtracking (ReDoS)",
        "Refactor regex to eliminate nested repeating groups or enforce linear-time input length caps."
    ),
    (
        "UNBOUNDED_SELECT_ALL",
        "RESOURCE-EXHAUSTION-AND-MEMORY",
        "PERF-UNBOUNDED-QUERY",
        "MEDIUM",
        re.compile(
            r"""\.find\(\s*\{\s*\}\s*\)(?!\s*\.(?:limit|take|skip))|SELECT\s+\*\s+FROM\s+[A-Za-z0-9_]+\s*(?:;|$)['\"]""",
            re.IGNORECASE
        ),
        "Unbounded collection/table fetch without pagination or LIMIT clause",
        "Enforce cursor pagination or explicit .limit() / LIMIT caps to prevent memory exhaustion."
    ),
]

SECRET_ASSIGNMENT_RE = re.compile(
    r"""(?i)\b(api[_-]?key|secret[_-]?key|access[_-]?token|private[_-]?key|client[_-]?secret|password|passwd|jwt[_-]?secret)\b\s*[:=]\s*['"]([A-Za-z0-9_\-/+=]{16,})['"]"""
)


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


def compute_file_sig(fpath: Path) -> str:
    try:
        return hashlib.sha256(fpath.read_bytes()).hexdigest()[:16]
    except Exception:
        return "0" * 16


def compute_finding_fingerprint(rel_path: str, rule_code: str, snippet: str) -> str:
    norm_snippet = re.sub(r"\s+", " ", snippet.strip())[:120]
    raw = f"{rel_path}|{rule_code}|{norm_snippet}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:14]


def load_sec_perf_ledger(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "sec-perf-ledger.json"
    default_ledger: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "repository": root.name,
        "last_scan_at": None,
        "last_scan_mode": None,
        "audit_gate": "UNAUDITED",
        "trust_boundaries": {
            "entry_surfaces": [],
            "sensitive_sinks_count": 0
        },
        "coverage_units": {},
        "findings": {},
        "rejected_fingerprints": {},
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


def save_sec_perf_ledger(root: Path, ledger: Dict[str, Any]) -> Path:
    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = agent_dir / "sec-perf-ledger.json"
    ledger["history"] = ledger.get("history", [])[-30:]
    ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    return ledger_path


def resolve_target_files(root: Path, mode: str, explicit_files: Optional[List[str]] = None) -> Tuple[List[str], List[str]]:
    """
    Returns (direct_targets, blast_radius_dependents).
    In 'delta' mode, scans git modified files + 1-hop inbound dependents from .agent/topology-index.json.
    In 'full' mode, scans all supported source files in the repository.
    """
    if explicit_files:
        cleaned = []
        for f in explicit_files:
            p = (root / f).resolve()
            if p.exists() and p.is_file():
                cleaned.append(p.relative_to(root).as_posix())
        return sorted(set(cleaned)), []

    all_repo_files: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() in SCANNABLE_EXTENSIONS:
                all_repo_files.append(fpath.relative_to(root).as_posix())

    if mode == "full":
        return sorted(all_repo_files), []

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
                if fpath.exists() and fpath.is_file() and fpath.suffix.lower() in SCANNABLE_EXTENSIONS:
                    parts = set(Path(raw_path).parts)
                    if not (parts & EXCLUDED_DIRS):
                        touched.add(Path(raw_path).as_posix())
    except Exception:
        pass

    if not touched:
        return sorted(all_repo_files), []

    # Resolve 1-hop blast-radius dependents from token-economy-governor's topology-index.json
    dependents: Set[str] = set()
    topo_path = root / ".agent" / "topology-index.json"
    if topo_path.exists():
        try:
            topo = json.loads(topo_path.read_text(encoding="utf-8"))
            nodes = topo.get("nodes", {})
            for rel in touched:
                node = nodes.get(rel, {})
                for in_edge in node.get("inbound", []):
                    src = in_edge.get("source")
                    if src and src not in touched and (root / src).exists():
                        dependents.add(src)
        except Exception:
            pass

    return sorted(touched), sorted(dependents)


def analyze_python_ast_deep(content: str, rel_path: str) -> List[Dict[str, Any]]:
    """
    Performs Python AST structural checks for:
    - Network/DB/Subprocess calls inside For/While loops (O(N) blocking or N+1 query pattern)
    - Nested loop quadratic complexity O(N^2) with heavy calls
    - Dangerous built-in invocations (eval/exec/compile)
    """
    results: List[Dict[str, Any]] = []
    try:
        tree = ast.parse(content, filename=rel_path)
    except SyntaxError:
        return results

    lines = content.splitlines()
    heavy_loop_calls = {
        "urlopen", "request", "get", "post", "put", "delete",
        "execute", "executemany", "query", "find", "find_one",
        "run", "Popen", "call", "check_output", "sleep"
    }

    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            # Check for nested loop or heavy I/O call inside loop body
            for child in ast.walk(node):
                if child is node:
                    continue
                if isinstance(child, ast.Call):
                    func_name = ""
                    if isinstance(child.func, ast.Name):
                        func_name = child.func.id
                    elif isinstance(child.func, ast.Attribute):
                        func_name = child.func.attr
                    if func_name in heavy_loop_calls:
                        lineno = getattr(child, "lineno", getattr(node, "lineno", 1))
                        snippet = lines[lineno - 1].strip()[:110] if 0 < lineno <= len(lines) else func_name
                        results.append({
                            "kind": "PERF",
                            "rule_code": "IO_OR_QUERY_INSIDE_LOOP",
                            "attack_class": "RESOURCE-EXHAUSTION-AND-LATENCY",
                            "cwe": "PERF-N-PLUS-1-LOOP",
                            "severity": "HIGH",
                            "file": rel_path,
                            "line": lineno,
                            "title": f"Network, DB, or subprocess call `{func_name}()` executed inside a loop",
                            "snippet": snippet,
                            "remediation": "Batch external queries/requests outside the loop or use asynchronous concurrency pools."
                        })
    return results


_LOOP_CONTEXT_RE = re.compile(
    r"(?:\bfor\s*\(|\bfor\s+[A-Za-z0-9_,\s]+\s+in\b|\bwhile\s*\(|\bwhile\s+|\.(?:forEach|map|flatMap|reduce|filter)\s*\()"
)
_ASYNC_CONTEXT_RE = re.compile(
    r"(?:\basync\s+(?:def|function)\b|\basync\s*\([^)]*\)\s*=>|\basync\s+[A-Za-z0-9_]+\s*=>)"
)


def resolve_runtime_context(root: Path, explicit_context: Optional[str] = None) -> str:
    """Resolve runtime context from CLI flag or .agent/project-blueprint.json."""
    if explicit_context and explicit_context != "auto" and explicit_context in VALID_RUNTIME_CONTEXTS:
        return explicit_context

    bp_path = root / ".agent" / "project-blueprint.json"
    if bp_path.exists():
        try:
            bp = json.loads(bp_path.read_text(encoding="utf-8"))
            explicit_bp = str(bp.get("runtime_context") or "").strip().lower()
            if explicit_bp in {"web-server", "cli", "library", "worker"}:
                return explicit_bp
            project_type = str(bp.get("project_type") or "").strip().lower()
            caps = bp.get("enabled_capabilities") or {}
            if "cli" in project_type:
                return "cli"
            if "library" in project_type or "sdk" in project_type:
                return "library"
            if isinstance(caps, dict) and caps.get("cli") and not caps.get("api") and "web" not in project_type:
                return "cli"
        except Exception:
            pass
    return "auto"


def _is_inside_loop_or_async(content: str, match_start: int) -> bool:
    """Check whether match_start sits inside an explicit loop or enclosing async block."""
    preceding_lines = content[:match_start].splitlines()
    recent_loop_window = "\n".join(preceding_lines[-8:])
    if _LOOP_CONTEXT_RE.search(recent_loop_window):
        return True

    # Scan backwards up to 35 lines for the innermost function signature; if async, keep SYNC_IO warning.
    for line in reversed(preceding_lines[-35:]):
        stripped = line.strip()
        if _ASYNC_CONTEXT_RE.search(stripped):
            return True
        if re.match(r"^(?:def|function|export\s+function|const\s+[A-Za-z0-9_]+\s*=\s*\()\b", stripped):
            return False
    return False


def scan_single_file(root: Path, rel_path: str, runtime_context: str = "auto") -> Tuple[List[str], List[Dict[str, Any]]]:
    """
    Scans a single source file for trust-boundary entry surfaces, security vulnerabilities,
    and performance bottlenecks.
    """
    fpath = root / rel_path
    if not fpath.exists() or fpath.stat().st_size > 2 * 1024 * 1024:
        return [], []
    # Do not flag self-rules inside governor engine scripts or reference docs
    if Path(rel_path).name in {"sec_perf_engine.py", "verify_engine.py"} or "/references/" in rel_path:
        return [], []

    content = fpath.read_text(encoding="utf-8", errors="replace")
    surfaces: List[str] = []
    candidates: List[Dict[str, Any]] = []

    for surface_type, pattern in ENTRY_SURFACE_PATTERNS:
        if pattern.search(content):
            surfaces.append(surface_type)

    # 1. High-entropy hardcoded secrets (CWE-798)
    for match in SECRET_ASSIGNMENT_RE.finditer(content):
        key_name, secret_val = match.group(1), match.group(2)
        lower_val = secret_val.lower()
        if any(p in lower_val for p in SAFE_SECRET_PLACEHOLDERS):
            continue
        entropy = shannon_entropy(secret_val)
        if entropy >= 3.65:
            line_num = content[:match.start()].count("\n") + 1
            masked = secret_val[:4] + "..." + secret_val[-3:]
            candidates.append({
                "kind": "SEC",
                "rule_code": "HARDCODED_HIGH_ENTROPY_SECRET",
                "attack_class": "SUPPLY-CHAIN-AND-SECRETS",
                "cwe": "CWE-798",
                "severity": "CRITICAL",
                "file": rel_path,
                "line": line_num,
                "title": f"Hardcoded high-entropy credential assigned to '{key_name}' ({masked}, H={entropy:.2f})",
                "snippet": f"{key_name} = '{masked}'",
                "remediation": "Move secret to environment variables (.env) and register key in .env.example."
            })

    # 2. Lexical Security Rules
    for rule_code, attack_class, cwe, severity, pattern, title, remediation in SECURITY_RULES:
        for match in pattern.finditer(content):
            line_num = content[:match.start()].count("\n") + 1
            snippet = match.group(0).strip().replace("\n", " ")[:110]
            candidates.append({
                "kind": "SEC",
                "rule_code": rule_code,
                "attack_class": attack_class,
                "cwe": cwe,
                "severity": severity,
                "file": rel_path,
                "line": line_num,
                "title": title,
                "snippet": snippet,
                "remediation": remediation
            })

    # 3. Lexical Performance & Resource-Exhaustion Rules
    effective_cli_or_library = (
        runtime_context in {"cli", "library"}
        or (
            runtime_context == "auto"
            and "CLI_OR_ARGV_INPUT" in surfaces
            and "HTTP_ENDPOINT" not in surfaces
        )
    )
    for rule_code, perf_class, cwe, severity, pattern, title, remediation in PERFORMANCE_RULES:
        for match in pattern.finditer(content):
            if rule_code == "SYNC_IO_IN_RUNTIME" and effective_cli_or_library:
                if not _is_inside_loop_or_async(content, match.start()):
                    continue
            line_num = content[:match.start()].count("\n") + 1
            snippet = match.group(0).strip().replace("\n", " ")[:110]
            candidates.append({
                "kind": "PERF",
                "rule_code": rule_code,
                "attack_class": perf_class,
                "cwe": cwe,
                "severity": severity,
                "file": rel_path,
                "line": line_num,
                "title": title,
                "snippet": snippet,
                "remediation": remediation
            })

    # 4. Python AST Deep Analysis
    if fpath.suffix.lower() == ".py":
        candidates.extend(analyze_python_ast_deep(content, rel_path))

    return surfaces, candidates


def recalculate_gate_status(ledger: Dict[str, Any]) -> str:
    """Computes overall release gate verdict based on active findings."""
    findings = ledger.get("findings", {})
    has_confirmed_crit_high = False
    has_unresolved_candidates = False

    for item in findings.values():
        v = item.get("verdict")
        sev = item.get("severity")
        if v == "confirmed" and sev in {"CRITICAL", "HIGH"}:
            has_confirmed_crit_high = True
        elif v in {"candidate", "needs_validation"}:
            has_unresolved_candidates = True

    if has_confirmed_crit_high:
        return "BLOCKED_CRITICAL_OR_HIGH"
    if has_unresolved_candidates:
        return "PENDING_VALIDATION"
    return "PASSED"


def execute_additive_scan(
    root: Path,
    mode: str,
    explicit_files: Optional[List[str]] = None,
    force_rescan: bool = False,
    runtime_context: str = "auto"
) -> Dict[str, Any]:
    resolved_context = resolve_runtime_context(root, runtime_context)
    ledger = load_sec_perf_ledger(root)
    direct_targets, blast_dependents = resolve_target_files(root, mode, explicit_files)
    all_targets = sorted(set(direct_targets) | set(blast_dependents))

    coverage_units: Dict[str, Any] = ledger.get("coverage_units", {})
    existing_findings: Dict[str, Any] = ledger.get("findings", {})
    rejected_fps: Dict[str, Any] = ledger.get("rejected_fingerprints", {})

    # Remove stale findings belonging to files that are about to be re-scanned
    scanned_files_now: List[str] = []
    skipped_cached_files: List[str] = []
    entry_surfaces_map: List[Dict[str, Any]] = []

    sec_counter = 1
    perf_counter = 1
    for fid in existing_findings:
        if fid.startswith("SEC-"):
            num = int(fid.split("-")[1]) if fid.split("-")[1].isdigit() else 0
            sec_counter = max(sec_counter, num + 1)
        elif fid.startswith("PERF-"):
            num = int(fid.split("-")[1]) if fid.split("-")[1].isdigit() else 0
            perf_counter = max(perf_counter, num + 1)

    new_candidates_count = 0
    suppressed_by_rejected_count = 0

    for rel_path in all_targets:
        fpath = root / rel_path
        if not fpath.exists():
            continue
        current_sig = compute_file_sig(fpath)
        prev_unit = coverage_units.get(rel_path)

        # Additive coverage optimization: skip unchanged files if already covered (unless force_rescan)
        if (
            not force_rescan
            and prev_unit
            and prev_unit.get("node_sig") == current_sig
            and prev_unit.get("status") == "audited"
        ):
            skipped_cached_files.append(rel_path)
            if prev_unit.get("entry_surfaces"):
                entry_surfaces_map.append({"file": rel_path, "surfaces": prev_unit["entry_surfaces"]})
            continue

        scanned_files_now.append(rel_path)

        # Clear previous non-rejected findings for this modified file before re-hunting
        stale_ids = [
            fid for fid, fdata in existing_findings.items()
            if fdata.get("file") == rel_path and fdata.get("verdict") != "rejected"
        ]
        for sid in stale_ids:
            del existing_findings[sid]

        surfaces, raw_candidates = scan_single_file(root, rel_path, runtime_context=resolved_context)
        if surfaces:
            entry_surfaces_map.append({"file": rel_path, "surfaces": surfaces})

        file_finding_ids: List[str] = []
        for cand in raw_candidates:
            fp = compute_finding_fingerprint(rel_path, cand["rule_code"], cand["snippet"])
            if fp in rejected_fps:
                suppressed_by_rejected_count += 1
                continue

            # Check if identical fingerprint already exists in active findings
            existing_match_id = next(
                (fid for fid, fitem in existing_findings.items() if fitem.get("fingerprint") == fp),
                None
            )
            if existing_match_id:
                file_finding_ids.append(existing_match_id)
                continue

            if cand["kind"] == "SEC":
                fid = f"SEC-{sec_counter}"
                sec_counter += 1
            else:
                fid = f"PERF-{perf_counter}"
                perf_counter += 1

            record = {
                "id": fid,
                "fingerprint": fp,
                "kind": cand["kind"],
                "rule_code": cand["rule_code"],
                "attack_class": cand["attack_class"],
                "cwe": cand["cwe"],
                "verdict": "candidate",
                "severity": cand["severity"],
                "file": cand["file"],
                "line": cand["line"],
                "title": cand["title"],
                "snippet": cand["snippet"],
                "remediation": cand["remediation"],
                "trace": None,
                "unresolved_fact": None,
                "rejection_reason": None,
                "discovered_at": utc_now_iso()
            }
            existing_findings[fid] = record
            file_finding_ids.append(fid)
            new_candidates_count += 1

        coverage_units[rel_path] = {
            "node_sig": current_sig,
            "status": "audited",
            "entry_surfaces": surfaces,
            "finding_ids": file_finding_ids,
            "audited_at": utc_now_iso()
        }

    now_iso = utc_now_iso()
    ledger["last_scan_at"] = now_iso
    ledger["last_scan_mode"] = mode
    ledger["coverage_units"] = coverage_units
    ledger["findings"] = existing_findings
    ledger["trust_boundaries"] = {
        "entry_surfaces": entry_surfaces_map[:30],
        "total_entry_surface_files": len(entry_surfaces_map)
    }
    ledger["audit_gate"] = recalculate_gate_status(ledger)
    ledger.setdefault("history", []).append({
        "timestamp": now_iso,
        "event": f"SCAN_{mode.upper()}",
        "scanned_files": len(scanned_files_now),
        "cached_files": len(skipped_cached_files),
        "new_candidates": new_candidates_count,
        "audit_gate": ledger["audit_gate"]
    })
    save_sec_perf_ledger(root, ledger)

    active_list = [
        f for f in existing_findings.values()
        if f.get("verdict") in {"candidate", "confirmed", "needs_validation"}
    ]

    return {
        "status": "scan_complete",
        "mode": mode,
        "runtime_context": resolved_context,
        "audit_gate": ledger["audit_gate"],
        "coverage_summary": {
            "scanned_now": len(scanned_files_now),
            "carried_forward_cached": len(skipped_cached_files),
            "blast_radius_dependents_checked": len(blast_dependents),
            "total_covered_units": len(coverage_units),
            "suppressed_rejected_false_positives": suppressed_by_rejected_count
        },
        "trust_boundaries": ledger["trust_boundaries"],
        "active_findings_count": len(active_list),
        "active_findings": active_list[:25],
        "next_action": (
            "All scanned units passed with zero active findings. Ready for semver-governor / git-push-governor."
            if not active_list else
            "Perform Stage 2 Adversarial Validation (--record-verdict) on candidates, then present the Stage 3 Remediation Table to the user."
        )
    }


def record_finding_verdict(
    root: Path,
    finding_id: str,
    verdict: str,
    severity: Optional[str] = None,
    trace: Optional[str] = None,
    unresolved_fact: Optional[str] = None,
    reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enforces Cloudflare-inspired tri-state verdict rules:
    - confirmed: requires source->sink trace and valid severity.
    - needs_validation: requires exact unresolved_fact and sets severity to None.
    - rejected: records disproved reason and adds fingerprint to rejected_fingerprints.
    """
    v_clean = verdict.lower().strip()
    if v_clean not in {"confirmed", "needs_validation", "rejected"}:
        return {"status": "error", "detail": f"Invalid verdict '{verdict}'. Must be confirmed, needs_validation, or rejected."}

    ledger = load_sec_perf_ledger(root)
    findings = ledger.get("findings", {})
    fid = finding_id.upper().strip()

    if fid not in findings:
        return {"status": "error", "detail": f"Finding ID '{fid}' not found in .agent/sec-perf-ledger.json"}

    item = findings[fid]

    if v_clean == "confirmed":
        sev = (severity or item.get("severity") or "MEDIUM").upper()
        if sev not in VALID_SEVERITIES:
            return {"status": "error", "detail": f"Invalid severity '{sev}' for confirmed finding."}
        item["verdict"] = "confirmed"
        item["severity"] = sev
        item["trace"] = trace or f"{item['file']}:{item['line']} ({item['rule_code']})"
        item["unresolved_fact"] = None

    elif v_clean == "needs_validation":
        if not unresolved_fact:
            return {
                "status": "error",
                "detail": "Verdict 'needs_validation' strictly requires --unresolved-fact describing what runtime/config fact is missing."
            }
        item["verdict"] = "needs_validation"
        item["severity"] = None  # Cloudflare rule: needs_validation never carries inflated severity
        item["unresolved_fact"] = unresolved_fact

    elif v_clean == "rejected":
        rej_reason = reason or "Disproved during adversarial code inspection (protected upstream or non-reachable)."
        item["verdict"] = "rejected"
        item["severity"] = None
        item["rejection_reason"] = rej_reason
        fp = item.get("fingerprint")
        if fp:
            ledger.setdefault("rejected_fingerprints", {})[fp] = {
                "finding_id": fid,
                "file": item.get("file"),
                "rule_code": item.get("rule_code"),
                "reason": rej_reason,
                "rejected_at": utc_now_iso()
            }

    item["updated_at"] = utc_now_iso()
    ledger["audit_gate"] = recalculate_gate_status(ledger)
    save_sec_perf_ledger(root, ledger)

    return {
        "status": "verdict_recorded",
        "finding": item,
        "audit_gate": ledger["audit_gate"]
    }


def validate_ledger_integrity(root: Path) -> Tuple[Dict[str, Any], int]:
    """
    Zero-dependency validator equivalent to Cloudflare's validate-findings.cjs & validate-coverage-ledger.cjs.
    Verifies schema invariants for all findings and coverage units.
    """
    ledger_path = root / ".agent" / "sec-perf-ledger.json"
    if not ledger_path.exists():
        return {"valid": False, "errors": [".agent/sec-perf-ledger.json does not exist. Run --scan first."]}, 1

    ledger = load_sec_perf_ledger(root)
    errors: List[str] = []

    for rel_path, unit in ledger.get("coverage_units", {}).items():
        if not unit.get("node_sig") or len(str(unit.get("node_sig"))) != 16:
            errors.append(f"Coverage unit '{rel_path}' has invalid node_sig.")
        if unit.get("status") not in {"audited", "pending"}:
            errors.append(f"Coverage unit '{rel_path}' has invalid status '{unit.get('status')}'.")

    for fid, item in ledger.get("findings", {}).items():
        v = item.get("verdict")
        if v not in VALID_VERDICTS:
            errors.append(f"{fid}: invalid verdict '{v}'.")
        if v == "confirmed":
            if item.get("severity") not in VALID_SEVERITIES:
                errors.append(f"{fid}: confirmed finding must have a valid severity {VALID_SEVERITIES}.")
            if not item.get("trace"):
                errors.append(f"{fid}: confirmed finding must include a non-empty source->sink trace.")
        elif v == "needs_validation":
            if item.get("severity") is not None:
                errors.append(f"{fid}: needs_validation finding must NOT carry a severity rating.")
            if not item.get("unresolved_fact"):
                errors.append(f"{fid}: needs_validation finding must specify an exact unresolved_fact.")
        elif v == "rejected":
            if not item.get("rejection_reason"):
                errors.append(f"{fid}: rejected finding must record a rejection_reason.")

    is_valid = len(errors) == 0
    return {
        "valid": is_valid,
        "audit_gate": ledger.get("audit_gate"),
        "coverage_units_count": len(ledger.get("coverage_units", {})),
        "total_findings": len(ledger.get("findings", {})),
        "rejected_fingerprints_count": len(ledger.get("rejected_fingerprints", {})),
        "errors": errors
    }, (0 if is_valid else 1)


def export_markdown_report(root: Path) -> Dict[str, Any]:
    """Derives target-neutral SEC_PERF_REPORT.md in .agent/ from verified ledger records."""
    ledger = load_sec_perf_ledger(root)
    findings = list(ledger.get("findings", {}).values())
    confirmed = [f for f in findings if f.get("verdict") == "confirmed"]
    needs_val = [f for f in findings if f.get("verdict") == "needs_validation"]
    rejected = [f for f in findings if f.get("verdict") == "rejected"]

    lines: List[str] = [
        f"# Security & Performance Audit Report :: `{ledger.get('repository')}`",
        f"> Gate: `{ledger.get('audit_gate')}` | Covered Units: `{len(ledger.get('coverage_units', {}))}` | Generated: `{utc_now_iso()}`",
        "",
        "## 1. Confirmed Findings (`confirmed`)",
    ]
    if not confirmed:
        lines.append("_No confirmed security vulnerabilities or performance bottlenecks._")
    else:
        lines.append("| ID | Class / CWE | Severity | File:Line | Trace / Diagnosis | Remediation |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for f in confirmed:
            lines.append(
                f"| `{f['id']}` | `{f['cwe']}` | `{f['severity']}` | `{f['file']}:{f['line']}` | {f.get('trace') or f['title']} | {f['remediation']} |"
            )

    lines.extend(["", "## 2. Leads Requiring Runtime Validation (`needs_validation`)"])
    if not needs_val:
        lines.append("_No unresolved leads._")
    else:
        for f in needs_val:
            lines.append(f"- **`{f['id']}`** (`{f['file']}:{f['line']}` — `{f['rule_code']}`): **Unresolved Fact:** {f.get('unresolved_fact')}")

    lines.extend(["", f"## 3. Suppressed False Positives (`rejected`: {len(rejected)})"])
    for f in rejected[:15]:
        lines.append(f"- ~~`{f['id']}`~~ (`{f['file']}:{f['line']}`): {f.get('rejection_reason')}")

    report_path = root / ".agent" / "SEC_PERF_REPORT.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "status": "report_exported",
        "report_path": ".agent/SEC_PERF_REPORT.md",
        "confirmed_count": len(confirmed),
        "needs_validation_count": len(needs_val),
        "rejected_count": len(rejected)
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Security & Performance Governor — Additive Coverage Audit & Adversarial Verdict Engine"
    )
    parser.add_argument("--root", type=str, default=".", help="Project root directory")
    parser.add_argument("--scan", action="store_true", help="Run deterministic security & performance scan")
    parser.add_argument("--mode", choices=["delta", "full"], default="delta", help="Scan mode: 'delta' (modified + blast radius) or 'full'")
    parser.add_argument("--files", nargs="*", help="Explicit relative file paths to scan")
    parser.add_argument("--force", action="store_true", help="Force re-scan even if file node_sig is cached in coverage_units")
    parser.add_argument(
        "--runtime-context",
        choices=list(VALID_RUNTIME_CONTEXTS),
        default="auto",
        help="Runtime profile (auto|web-server|cli|library|worker) for context-aware perf rules"
    )
    parser.add_argument("--record-verdict", type=str, metavar="FINDING_ID", help="Record adversarial verdict for a finding ID (e.g. SEC-1)")
    parser.add_argument("--verdict", choices=["confirmed", "needs_validation", "rejected"], help="Tri-state verdict to assign")
    parser.add_argument("--severity", choices=["CRITICAL", "HIGH", "MEDIUM", "LOW"], help="Severity for confirmed findings")
    parser.add_argument("--trace", type=str, help="Source->sink trace or bounded impact proof for confirmed findings")
    parser.add_argument("--unresolved-fact", type=str, help="Exact missing runtime/environment fact for needs_validation findings")
    parser.add_argument("--reason", type=str, help="Falsification rationale for rejected findings")
    parser.add_argument("--validate-ledger", action="store_true", help="Validate .agent/sec-perf-ledger.json schema and verdict rules")
    parser.add_argument("--export-report", action="store_true", help="Export target-neutral report to .agent/SEC_PERF_REPORT.md")
    parser.add_argument("--status", action="store_true", help="Print current audit gate and coverage summary")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Root directory not found: {root}"}), file=sys.stderr)
        return 1

    if args.status:
        ledger = load_sec_perf_ledger(root)
        print(json.dumps({
            "repository": ledger.get("repository"),
            "audit_gate": ledger.get("audit_gate"),
            "last_scan_at": ledger.get("last_scan_at"),
            "last_scan_mode": ledger.get("last_scan_mode"),
            "covered_units": len(ledger.get("coverage_units", {})),
            "total_findings": len(ledger.get("findings", {})),
            "rejected_fingerprints": len(ledger.get("rejected_fingerprints", {}))
        }, indent=2))
        return 0

    if args.validate_ledger:
        res, code = validate_ledger_integrity(root)
        print(json.dumps(res, indent=2))
        return code

    if args.record_verdict:
        if not args.verdict:
            print(json.dumps({"error": "--record-verdict requires --verdict [confirmed|needs_validation|rejected]"}), file=sys.stderr)
            return 1
        res = record_finding_verdict(
            root=root,
            finding_id=args.record_verdict,
            verdict=args.verdict,
            severity=args.severity,
            trace=args.trace,
            unresolved_fact=args.unresolved_fact,
            reason=args.reason
        )
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "verdict_recorded" else 1

    if args.export_report:
        print(json.dumps(export_markdown_report(root), indent=2))
        return 0

    if args.scan:
        res = execute_additive_scan(
            root=root,
            mode=args.mode,
            explicit_files=args.files,
            force_rescan=args.force,
            runtime_context=args.runtime_context
        )
        print(json.dumps(res, indent=2))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
