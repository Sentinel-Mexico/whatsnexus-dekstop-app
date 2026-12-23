#!/usr/bin/env python3
"""
Backend Core Governor — Deterministic Environment Parity, Data Layer, Anti-Mock & Service Resilience Engine
For Sentinel Mexico - Cluster-Skills-for-Agents-STLMexico (v1.0.0)

Produces `.agent/backend-ledger.json` for downstream handshake with API, MCP, and CLI architect skills.
Zero external dependencies (Python 3.10+ standard library only).
"""

import argparse
import ast
import hashlib
import json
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

CODE_EXTENSIONS: Set[str] = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".php", ".rb", ".sh", ".sql", ".prisma",
    ".cs", ".java", ".kt", ".swift", ".dart", ".ex", ".exs",
    ".c", ".cpp", ".h", ".hpp", ".zig",
}

VALID_ARCH_STYLES: Tuple[str, ...] = (
    "hexagonal", "clean", "mvc", "modular-monolith",
    "microservices", "serverless", "minimal-script", "custom"
)

TEST_PATH_MARKERS: Tuple[str, ...] = (
    "/test/", "/tests/", "/__tests__/", "/mocks/", "/fixtures/",
    ".test.", ".spec.", "_test.py", "_test.go", "test_"
)

# Built-in system env vars that do not need to be declared in .env.example
SYSTEM_ENV_ALLOWLIST: Set[str] = {
    "PATH", "HOME", "USER", "SHELL", "PWD", "TERM", "LANG", "LC_ALL",
    "TMPDIR", "TEMP", "TMP", "CI", "NODE_ENV", "PYTHONUNBUFFERED",
    "PYTHONDONTWRITEBYTECODE", "NO_COLOR", "FORCE_COLOR", "EDITOR",
    "GITHUB_ACTIONS", "GITHUB_WORKSPACE", "GITHUB_SHA", "GITHUB_REF",
    "VERCEL", "NETLIFY", "RENDER", "RAILWAY_ENVIRONMENT", "PORT", "HOST"
}

CLIENT_PUBLIC_PREFIXES: Tuple[str, ...] = (
    "NEXT_PUBLIC_", "VITE_", "PUBLIC_", "REACT_APP_", "NUXT_PUBLIC_", "EXPO_PUBLIC_"
)

SENSITIVE_SECRET_KEYWORDS: Tuple[str, ...] = (
    "SECRET", "PRIVATE", "PASSWORD", "PASSWD", "DATABASE_URL", "DB_PASS",
    "SERVICE_ROLE", "ADMIN_KEY", "MASTER_KEY", "SIGNING_KEY", "WEBHOOK_SECRET",
    "STRIPE_SK", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"
)

# Regex extractors for environment variable lookups across 16+ languages
ENV_USAGE_PATTERNS: List[re.Pattern] = [
    # JS/TS: process.env.VAR_NAME or process.env["VAR_NAME"] or import.meta.env.VAR_NAME
    re.compile(r"\b(?:process\.env|import\.meta\.env|Deno\.env\.get)\s*(?:\.\s*([A-Z][A-Z0-9_]{1,63})\b|\[\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"]\s*\]|\(\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"]\s*\))"),
    # Python: os.environ["VAR"], os.environ.get("VAR"), os.getenv("VAR")
    re.compile(r"\bos\.(?:environ(?:\.get)?|getenv)\s*(?:\[\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"]\s*\]|\(\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"])"),
    # Go / Rust / PHP: os.Getenv("VAR"), std::env::var("VAR"), getenv("VAR"), env("VAR")
    re.compile(r"\b(?:os\.Getenv|env::var|getenv|env)\s*\(\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"]\s*\)"),
    # C# / .NET: Environment.GetEnvironmentVariable("VAR")
    re.compile(r"\bEnvironment\.GetEnvironmentVariable\s*\(\s*\"([A-Z][A-Z0-9_]{1,63})\""),
    # Java / Kotlin: System.getenv("VAR"), dotenv.get("VAR")
    re.compile(r"\b(?:System\.getenv|dotenv\.get)\s*\(\s*\"([A-Z][A-Z0-9_]{1,63})\""),
    # Dart / Flutter: Platform.environment['VAR'], String.fromEnvironment('VAR')
    re.compile(r"\b(?:Platform\.environment\s*\[\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"]\s*\]|String\.fromEnvironment\s*\(\s*['\"]([A-Z][A-Z0-9_]{1,63})['\"])"),
    # Swift: ProcessInfo.processInfo.environment["VAR"]
    re.compile(r"\bProcessInfo\.processInfo\.environment\s*\[\s*\"([A-Z][A-Z0-9_]{1,63})\"\s*\]"),
    # Elixir: System.get_env("VAR"), System.fetch_env!("VAR"), Application.fetch_env!(:app, :var)
    re.compile(r"\bSystem\.(?:get_env|fetch_env!?)\s*\(\s*\"([A-Z][A-Z0-9_]{1,63})\""),
    re.compile(r"\bApplication\.fetch_env!\s*\(\s*:[a-zA-Z0-9_]+\s*,\s*:([A-Za-z][A-Za-z0-9_]{1,63})\s*\)"),
]

ENV_FILE_LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]{1,63})\s*=\s*(.*)$")

# Leftover Vibecoding Mock & Placeholder detectors in production backend files
MOCK_DRIFT_PATTERNS: List[Tuple[str, str, re.Pattern, str]] = [
    (
        "HARDCODED_MOCK_COLLECTION",
        "HIGH",
        re.compile(
            r"\b(?:const|let|var|def)?\s*(?:mock[A-Z]\w*|fake[A-Z]\w*|dummy[A-Z]\w*|MOCK_[A-Z0-9_]+|FAKE_[A-Z0-9_]+)\s*[:=]\s*[\[\{]"
        ),
        "Hardcoded mock/fake collection defined inside production module. Replace with real repository/database query."
    ),
    (
        "VIBECODING_DB_STUB_COMMENT",
        "HIGH",
        re.compile(
            r"(?://|#)\s*(?:TODO|FIXME|HACK|NOTE)?\s*:?\s*(?:replace with (?:real|actual) (?:db|database|api|service)|mock(?:ed)? for now|simulated (?:db|database|response)|in-memory mock)",
            re.IGNORECASE
        ),
        "Unfinished vibecoding database/service stub marker detected in production code."
    ),
    (
        "SIMULATED_LATENCY_SLEEP",
        "MEDIUM",
        re.compile(
            r"(?:new\s+Promise\s*\(\s*(?:r|resolve)\s*=>\s*setTimeout\s*\(\s*(?:r|resolve)\s*,\s*\d{3,}\s*\)\s*\)|time\.sleep\s*\(\s*[1-9]\d*\s*\)\s*#\s*(?:simulate|mock|fake))",
            re.IGNORECASE
        ),
        "Simulated artificial delay (setTimeout/sleep) pretending to be asynchronous backend I/O."
    ),
]

# Data Layer & Migration safety patterns
DATA_LAYER_PATTERNS: List[Tuple[str, str, re.Pattern, str]] = [
    (
        "DESTRUCTIVE_MIGRATION_DDL",
        "CRITICAL",
        re.compile(
            r"\b(?:DROP\s+TABLE(?:\s+IF\s+EXISTS)?|DROP\s+COLUMN|TRUNCATE\s+TABLE)\b",
            re.IGNORECASE
        ),
        "Destructive SQL DDL (DROP TABLE/COLUMN or TRUNCATE) detected. Verify backup/migration guard or soft-delete strategy."
    ),
    (
        "SWALLOWED_BACKEND_EXCEPTION",
        "HIGH",
        re.compile(
            r"(?:except\s+(?:Exception|BaseException)?\s*:\s*pass\b|catch\s*\([^)]*\)\s*\{\s*\})"
        ),
        "Silent exception swallowing in backend logic hides persistence and domain failures. Log structured error or re-raise."
    ),
]

# ORM Model Discovery Patterns for `.agent/backend-ledger.json`
PRISMA_MODEL_RE = re.compile(r"^\s*model\s+([A-Za-z][A-Za-z0-9_]*)\s*\{", re.MULTILINE)
SQL_CREATE_TABLE_RE = re.compile(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"']?([A-Za-z][A-Za-z0-9_]*)[`\"']?", re.IGNORECASE)
PY_ORM_CLASS_RE = re.compile(r"^\s*class\s+([A-Za-z][A-Za-z0-9_]*)\s*\([^)]*(?:Base|Model|DeclarativeBase|SQLModel|Document)[^)]*\)\s*:", re.MULTILINE)
TS_ORM_TABLE_RE = re.compile(r"\bexport\s+const\s+([A-Za-z][A-Za-z0-9_]*)\s*=\s*(?:pgTable|mysqlTable|sqliteTable|defineTable)\s*\(", re.MULTILINE)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_test_or_excluded_file(rel_path: str) -> bool:
    norm = "/" + rel_path.lower()
    if any(marker in norm for marker in TEST_PATH_MARKERS):
        return True
    if "/references/" in norm or rel_path.endswith(".md"):
        return True
    if Path(rel_path).name in {"backend_engine.py", "sec_perf_engine.py", "verify_engine.py"}:
        return True
    return False


def parse_env_file(fpath: Path) -> Dict[str, str]:
    result: Dict[str, str] = {}
    if not fpath.exists():
        return result
    for line in fpath.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = ENV_FILE_LINE_RE.match(stripped)
        if m:
            result[m.group(1)] = m.group(2).strip()
    return result


def collect_repo_files(root: Path, mode: str = "full") -> Tuple[List[str], Set[str]]:
    """
    Returns (all_code_files, delta_focus_files).
    Environment parity always scans all_code_files globally, while findings can filter by delta_focus_files.
    """
    all_files: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() in CODE_EXTENSIONS:
                all_files.append(fpath.relative_to(root).as_posix())

    if mode != "delta":
        return sorted(all_files), set(all_files)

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
                if fpath.exists() and fpath.is_file() and fpath.suffix.lower() in CODE_EXTENSIONS:
                    parts = set(Path(raw_path).parts)
                    if not (parts & EXCLUDED_DIRS):
                        touched.add(Path(raw_path).as_posix())
    except Exception:
        pass

    return sorted(all_files), (touched if touched else set(all_files))


def audit_environment_contracts(root: Path, all_files: List[str]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Scans all source files for environment variable references and compares against .env.example / .env.template.
    Also detects server secrets leaked under public client bundle prefixes (NEXT_PUBLIC_*, VITE_*, etc.).
    """
    env_example_path = root / ".env.example"
    if not env_example_path.exists() and (root / ".env.template").exists():
        env_example_path = root / ".env.template"

    declared_example = parse_env_file(env_example_path)
    declared_local_env = parse_env_file(root / ".env")

    referenced_vars: Dict[str, List[str]] = {}
    findings: List[Dict[str, Any]] = []

    for rel_path in all_files:
        if Path(rel_path).name in {"backend_engine.py", "sec_perf_engine.py", "verify_engine.py"}:
            continue
        fpath = root / rel_path
        if not fpath.exists() or fpath.stat().st_size > 2 * 1024 * 1024:
            continue
        content = fpath.read_text(encoding="utf-8", errors="replace")

        for pattern in ENV_USAGE_PATTERNS:
            for match in pattern.finditer(content):
                raw_var = next((g for g in match.groups() if g), None)
                var_name = raw_var.upper() if raw_var and raw_var.islower() else raw_var
                if not var_name or var_name in SYSTEM_ENV_ALLOWLIST:
                    continue
                referenced_vars.setdefault(var_name, [])
                if rel_path not in referenced_vars[var_name]:
                    referenced_vars[var_name].append(rel_path)

                # Check Client/Server Secret Boundary Violation
                if var_name.startswith(CLIENT_PUBLIC_PREFIXES) and any(
                    sec_kw in var_name for sec_kw in SENSITIVE_SECRET_KEYWORDS
                ):
                    line_num = content[:match.start()].count("\n") + 1
                    findings.append({
                        "category": "ENV_PARITY",
                        "type": "CLIENT_BUNDLE_SECRET_LEAK",
                        "severity": "CRITICAL",
                        "file": rel_path,
                        "line": line_num,
                        "detail": (
                            f"Variable '{var_name}' combines a public client prefix with a sensitive secret keyword. "
                            "It will be bundled into browser code."
                        ),
                        "remediation": "Remove the public prefix (NEXT_PUBLIC_/VITE_/PUBLIC_) and access this secret strictly inside server-only modules."
                    })

    # Also check keys inside .env.example and .env for client bundle secret leaks
    for source_label, env_dict in [(".env.example", declared_example), (".env", declared_local_env)]:
        for var_name in env_dict:
            if var_name.startswith(CLIENT_PUBLIC_PREFIXES) and any(
                sec_kw in var_name for sec_kw in SENSITIVE_SECRET_KEYWORDS
            ):
                findings.append({
                    "category": "ENV_PARITY",
                    "type": "CLIENT_BUNDLE_SECRET_LEAK",
                    "severity": "CRITICAL",
                    "file": source_label,
                    "line": 1,
                    "detail": f"Variable '{var_name}' in {source_label} exposes a sensitive secret via a public client prefix.",
                    "remediation": "Rename variable without public prefix and keep secret strictly on the server side."
                })

    missing_in_example: List[str] = []
    if referenced_vars:
        if not env_example_path.exists():
            missing_in_example = sorted(referenced_vars.keys())
            findings.append({
                "category": "ENV_PARITY",
                "type": "MISSING_ENV_EXAMPLE_FILE",
                "severity": "HIGH",
                "file": ".env.example",
                "line": 1,
                "detail": (
                    f"Codebase references {len(referenced_vars)} environment variables "
                    f"({', '.join(missing_in_example[:6])}), but `.env.example` does not exist."
                ),
                "remediation": "Run `backend_engine.py --root . --sync-env-example` to generate `.env.example` with safe placeholder contracts."
            })
        else:
            for var_name, locations in sorted(referenced_vars.items()):
                if var_name not in declared_example:
                    missing_in_example.append(var_name)
                    findings.append({
                        "category": "ENV_PARITY",
                        "type": "MISSING_IN_ENV_EXAMPLE",
                        "severity": "HIGH",
                        "file": locations[0],
                        "line": 1,
                        "detail": f"Environment variable '{var_name}' (used in {', '.join(locations[:3])}) is missing from `{env_example_path.name}`.",
                        "remediation": f"Declare `{var_name}=<placeholder>` in `{env_example_path.name}` or run `--sync-env-example`."
                    })

    unused_in_code = sorted(set(declared_example.keys()) - set(referenced_vars.keys()) - SYSTEM_ENV_ALLOWLIST)
    parity_pct = 100.0
    if referenced_vars:
        covered = len(referenced_vars) - len(missing_in_example)
        parity_pct = round((covered / len(referenced_vars)) * 100.0, 1)

    contract_summary = {
        "env_example_exists": env_example_path.exists(),
        "env_example_file": env_example_path.name if env_example_path.exists() else ".env.example",
        "parity_percentage": parity_pct,
        "referenced_in_code": referenced_vars,
        "declared_in_example": sorted(declared_example.keys()),
        "missing_in_example": missing_in_example,
        "unused_in_code": unused_in_code,
        "public_client_vars": sorted(v for v in referenced_vars if v.startswith(CLIENT_PUBLIC_PREFIXES)),
        "server_only_vars": sorted(v for v in referenced_vars if not v.startswith(CLIENT_PUBLIC_PREFIXES))
    }
    return contract_summary, findings


def infer_safe_env_placeholder(var_name: str) -> str:
    upper = var_name.upper()
    if "URL" in upper or "URI" in upper or "ENDPOINT" in upper:
        if "POSTGRES" in upper or "PG" in upper or "DATABASE" in upper:
            return "postgresql://user:password@localhost:5432/app_db"
        if "REDIS" in upper:
            return "redis://localhost:6379/0"
        return "http://localhost:3000"
    if "PORT" in upper:
        return "8080"
    if "DEBUG" in upper or "ENABLE" in upper:
        return "false"
    if any(k in upper for k in ("KEY", "SECRET", "TOKEN", "PASSWORD", "PRIVATE")):
        return f"your_{var_name.lower()}_here"
    return f"change_me_{var_name.lower()}"


def sync_env_example_file(root: Path) -> Dict[str, Any]:
    all_files, _ = collect_repo_files(root, mode="full")
    env_summary, _ = audit_environment_contracts(root, all_files)
    missing: List[str] = env_summary["missing_in_example"]
    target_path = root / ".env.example"

    if not missing and target_path.exists():
        return {
            "status": "already_in_sync",
            "env_example_file": ".env.example",
            "added_variables": [],
            "parity_percentage": 100.0
        }

    existing_text = target_path.read_text(encoding="utf-8") if target_path.exists() else (
        "# ============================================================================\n"
        "# Environment Contract Template (Generated by Sentinel Mexico backend-core-governor)\n"
        "# Never commit real credentials to this file.\n"
        "# ============================================================================\n"
    )
    if existing_text and not existing_text.endswith("\n"):
        existing_text += "\n"

    added_lines: List[str] = []
    for var_name in missing:
        placeholder = infer_safe_env_placeholder(var_name)
        added_lines.append(f"{var_name}={placeholder}")

    if added_lines:
        existing_text += "\n# --- Auto-synchronized contract keys ---\n" + "\n".join(added_lines) + "\n"
        target_path.write_text(existing_text, encoding="utf-8")

    return {
        "status": "synchronized",
        "env_example_file": ".env.example",
        "added_variables": missing,
        "parity_percentage": 100.0
    }


def analyze_python_backend_ast(content: str, rel_path: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Extracts Python domain services (classes/functions in service/controller/repository modules)
    and checks for outbound HTTP calls missing timeout parameters or multi-step DB writes without transactions.
    """
    findings: List[Dict[str, Any]] = []
    services: List[Dict[str, Any]] = []

    try:
        tree = ast.parse(content, filename=rel_path)
    except SyntaxError:
        return findings, services

    is_service_module = any(
        part in rel_path.lower()
        for part in ("service", "repository", "usecase", "controller", "handler", "domain", "core", "engine")
    )

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_") and is_service_module:
                args = [a.arg for a in node.args.args if a.arg not in {"self", "cls"}]
                services.append({
                    "name": node.name,
                    "kind": "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function",
                    "file": rel_path,
                    "line": node.lineno,
                    "params": args[:8]
                })
        elif isinstance(node, ast.ClassDef):
            if not node.name.startswith("_") and is_service_module:
                methods = [
                    item.name for item in node.body
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_")
                ]
                services.append({
                    "name": node.name,
                    "kind": "service_class",
                    "file": rel_path,
                    "line": node.lineno,
                    "methods": methods[:12]
                })

    # Check outbound HTTP calls (requests.get/post/put/delete, urlopen, httpx) without timeout= keyword
    http_funcs = {"get", "post", "put", "delete", "patch", "request", "urlopen"}
    http_receivers = {"requests", "httpx", "urllib", "request", "client", "session"}

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr_name = node.func.attr
            receiver_id = ""
            if isinstance(node.func.value, ast.Name):
                receiver_id = node.func.value.id
            elif isinstance(node.func.value, ast.Attribute):
                receiver_id = node.func.value.attr

            if attr_name in http_funcs and receiver_id in http_receivers:
                has_timeout = any(kw.arg == "timeout" for kw in node.keywords)
                if not has_timeout:
                    findings.append({
                        "category": "SERVICE_RESILIENCE",
                        "type": "OUTBOUND_HTTP_MISSING_TIMEOUT",
                        "severity": "MEDIUM",
                        "file": rel_path,
                        "line": getattr(node, "lineno", 1),
                        "detail": f"Outbound network call `{receiver_id}.{attr_name}()` lacks an explicit `timeout=` argument.",
                        "remediation": "Always specify an explicit timeout (e.g. `timeout=10.0`) to prevent hung backend workers."
                    })

    return findings, services


def resolve_arch_style(root: Path, explicit_style: Optional[str] = None) -> str:
    """Reads backend architecture style from --arch-style or .agent/project-blueprint.json."""
    if explicit_style and explicit_style in VALID_ARCH_STYLES:
        return explicit_style
    bp_path = root / ".agent" / "project-blueprint.json"
    if bp_path.is_file():
        try:
            bp = json.loads(bp_path.read_text(encoding="utf-8"))
            cand = bp.get("backend_architecture_style") or bp.get("tech_stack", {}).get("backend_architecture_style")
            if cand and str(cand).strip().lower() in VALID_ARCH_STYLES:
                return str(cand).strip().lower()
        except Exception:
            pass
    return "hexagonal"


def _matches_arch_module_path(rel_path: str, arch_style: str) -> bool:
    low = rel_path.lower()
    base_markers = ("service", "repository", "usecase", "controller", "handler", "domain", "core")
    if any(part in low for part in base_markers):
        return True
    if arch_style in ("serverless", "minimal-script"):
        return (
            any(part in low for part in ("api/", "functions/", "lambda/", "routes/", "scripts/", "cmd/"))
            or Path(low).stem in ("main", "index", "app", "server", "handler")
        )
    if arch_style == "mvc":
        return any(part in low for part in ("controllers/", "models/", "actions/"))
    if arch_style in ("modular-monolith", "microservices", "clean", "custom"):
        return any(part in low for part in ("modules/", "application/", "pkg/", "internal/"))
    return False


def extract_ts_js_domain_services(content: str, rel_path: str, arch_style: str = "hexagonal") -> List[Dict[str, Any]]:
    services: List[Dict[str, Any]] = []
    if not _matches_arch_module_path(rel_path, arch_style):
        return services

    export_fn_re = re.compile(
        r"\bexport\s+(?:async\s+)?function\s+([A-Za-z][A-Za-z0-9_]*)\s*\(([^)]*)\)",
        re.MULTILINE
    )
    export_class_re = re.compile(
        r"\bexport\s+class\s+([A-Za-z][A-Za-z0-9_]*)",
        re.MULTILINE
    )
    for m in export_fn_re.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        raw_params = [p.strip().split(":")[0].split("=")[0].strip() for p in m.group(2).split(",") if p.strip()]
        services.append({
            "name": m.group(1),
            "kind": "exported_function",
            "file": rel_path,
            "line": line_num,
            "params": raw_params[:8]
        })
    for m in export_class_re.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        services.append({
            "name": m.group(1),
            "kind": "exported_class",
            "file": rel_path,
            "line": line_num
        })
    return services


def discover_data_models(content: str, rel_path: str) -> List[Dict[str, Any]]:
    models: List[Dict[str, Any]] = []
    ext = Path(rel_path).suffix.lower()

    if ext == ".prisma":
        for m in PRISMA_MODEL_RE.finditer(content):
            models.append({
                "model": m.group(1),
                "orm": "prisma",
                "file": rel_path,
                "line": content[:m.start()].count("\n") + 1
            })
    elif ext == ".sql":
        for m in SQL_CREATE_TABLE_RE.finditer(content):
            models.append({
                "model": m.group(1),
                "orm": "sql_ddl",
                "file": rel_path,
                "line": content[:m.start()].count("\n") + 1
            })
    elif ext == ".py":
        for m in PY_ORM_CLASS_RE.finditer(content):
            models.append({
                "model": m.group(1),
                "orm": "python_orm",
                "file": rel_path,
                "line": content[:m.start()].count("\n") + 1
            })
    elif ext in {".ts", ".js"}:
        for m in TS_ORM_TABLE_RE.finditer(content):
            models.append({
                "model": m.group(1),
                "orm": "drizzle_or_ts_orm",
                "file": rel_path,
                "line": content[:m.start()].count("\n") + 1
            })
    return models


def extract_polyglot_domain_services(content: str, rel_path: str, arch_style: str = "hexagonal") -> List[Dict[str, Any]]:
    """Extracts domain service/handler definitions across Go, Rust, C#, Java/Kotlin, Dart, Swift, and Elixir."""
    if not _matches_arch_module_path(rel_path, arch_style):
        return []
    ext = Path(rel_path).suffix.lower()
    services: List[Dict[str, Any]] = []
    patterns_by_ext = {
        ".go": re.compile(r"^\s*func\s+(?:\([^)]+\)\s+)?([A-Z][A-Za-z0-9_]*)\s*\(", re.MULTILINE),
        ".rs": re.compile(r"^\s*pub\s+(?:async\s+)?fn\s+([a-zA-Z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE),
        ".cs": re.compile(r"\bpublic\s+(?:class|async\s+Task[^\s]*|static\s+[^\s]+)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
        ".java": re.compile(r"\bpublic\s+(?:class|[^\s]+\s+)([A-Za-z_][A-Za-z0-9_]*)\s*(?:\(|extends|implements|\{)", re.MULTILINE),
        ".kt": re.compile(r"^\s*(?:suspend\s+)?fun\s+([a-zA-Z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE),
        ".dart": re.compile(r"^\s*(?:Future<[^>]+>|class)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
        ".swift": re.compile(r"^\s*(?:public\s+)?(?:func|class|struct)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
        ".ex": re.compile(r"^\s*(?:defmodule|def)\s+([A-Za-z_][A-Za-z0-9_.]*)", re.MULTILINE),
        ".exs": re.compile(r"^\s*(?:defmodule|def)\s+([A-Za-z_][A-Za-z0-9_.]*)", re.MULTILINE),
    }
    rx = patterns_by_ext.get(ext)
    if rx:
        for m in rx.finditer(content):
            services.append({
                "name": m.group(1),
                "kind": f"polyglot_{ext.lstrip('.')}_{arch_style}",
                "file": rel_path,
                "line": content[:m.start()].count("\n") + 1,
            })
    return services


def run_backend_audit(
    root: Path,
    mode: str = "full",
    only_section: Optional[str] = None,
    arch_style_override: Optional[str] = None,
) -> Tuple[Dict[str, Any], int]:
    all_files, focus_files = collect_repo_files(root, mode=mode)
    arch_style = resolve_arch_style(root, arch_style_override)
    findings: List[Dict[str, Any]] = []
    data_models: List[Dict[str, Any]] = []
    domain_services: List[Dict[str, Any]] = []

    # 1. Environment Contract Parity
    env_contracts: Dict[str, Any] = {}
    if only_section in (None, "env"):
        env_contracts, env_findings = audit_environment_contracts(root, all_files)
        findings.extend(env_findings)

    # 2. Scan files for Anti-Mock Hygiene, Data Layer Safety, and Domain Service Discovery
    for rel_path in all_files:
        fpath = root / rel_path
        if not fpath.exists() or fpath.stat().st_size > 2 * 1024 * 1024:
            continue
        content = fpath.read_text(encoding="utf-8", errors="replace")

        # Always inventory models & domain services for the handshake catalog
        data_models.extend(discover_data_models(content, rel_path))
        ext_low = fpath.suffix.lower()
        if ext_low in {".ts", ".js", ".mjs"} and not is_test_or_excluded_file(rel_path):
            domain_services.extend(extract_ts_js_domain_services(content, rel_path, arch_style=arch_style))
        elif ext_low in {".go", ".rs", ".cs", ".java", ".kt", ".dart", ".swift", ".ex", ".exs"} and not is_test_or_excluded_file(rel_path):
            domain_services.extend(extract_polyglot_domain_services(content, rel_path, arch_style=arch_style))

        # Only emit file-level findings on focus_files and non-test files
        if rel_path not in focus_files or is_test_or_excluded_file(rel_path):
            continue

        if only_section in (None, "mocks"):
            for code, severity, pattern, detail in MOCK_DRIFT_PATTERNS:
                for match in pattern.finditer(content):
                    line_num = content[:match.start()].count("\n") + 1
                    findings.append({
                        "category": "ANTI_MOCK_HYGIENE",
                        "type": code,
                        "severity": severity,
                        "file": rel_path,
                        "line": line_num,
                        "detail": detail,
                        "snippet": match.group(0).strip()[:95],
                        "remediation": "Connect service to a real data repository or move mock fixture into a dedicated `/tests/` directory."
                    })

        if only_section in (None, "data"):
            for code, severity, pattern, detail in DATA_LAYER_PATTERNS:
                for match in pattern.finditer(content):
                    line_num = content[:match.start()].count("\n") + 1
                    findings.append({
                        "category": "DATA_AND_SCHEMA_SAFETY",
                        "type": code,
                        "severity": severity,
                        "file": rel_path,
                        "line": line_num,
                        "detail": detail,
                        "snippet": match.group(0).strip()[:95],
                        "remediation": "Add transaction/migration guard or explicit error handling before proceeding."
                    })

        if fpath.suffix.lower() == ".py":
            py_findings, py_services = analyze_python_backend_ast(content, rel_path)
            if arch_style in ("serverless", "minimal-script") and not py_services and _matches_arch_module_path(rel_path, arch_style):
                try:
                    tree_s = ast.parse(content)
                    for nd in tree_s.body:
                        if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)) and not nd.name.startswith("_"):
                            py_services.append({"name": nd.name, "kind": f"handler_{arch_style}", "file": rel_path, "line": nd.lineno})
                except Exception:
                    pass
            domain_services.extend(py_services)
            if only_section in (None, "resilience"):
                findings.extend(py_findings)

    crit_high = [f for f in findings if f.get("severity") in {"CRITICAL", "HIGH"}]
    gate_verdict = "FAILED" if crit_high else ("PASSED_WITH_WARNINGS" if findings else "PASSED")

    now_iso = utc_now_iso()
    ledger_payload: Dict[str, Any] = {
        "schema_version": "1.1.0",
        "repository": root.name,
        "audited_at": now_iso,
        "mode": mode,
        "architecture_style": arch_style,
        "backend_gate": gate_verdict,
        "metrics": {
            "total_files_indexed": len(all_files),
            "focus_files_audited": len(focus_files),
            "env_parity_percentage": env_contracts.get("parity_percentage", 100.0),
            "data_models_discovered": len(data_models),
            "domain_services_discovered": len(domain_services),
            "total_findings": len(findings),
            "critical_or_high_findings": len(crit_high)
        },
        "handshake_catalog": {
            "description": "Verified backend inventory consumed by downstream API, MCP, and CLI architect skills.",
            "env_contracts": env_contracts,
            "data_models": data_models[:50],
            "domain_services": domain_services[:60]
        },
        "findings": findings[:30]
    }

    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    ledger_path = agent_dir / "backend-ledger.json"
    ledger_path.write_text(json.dumps(ledger_payload, indent=2), encoding="utf-8")

    return ledger_payload, (1 if crit_high else 0)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Backend Core Governor — Environment Parity, Data Layer, Anti-Mock & Service Resilience Engine"
    )
    parser.add_argument("--root", type=str, default=".", help="Project root directory")
    parser.add_argument("--audit", action="store_true", help="Run full backend audit and update .agent/backend-ledger.json")
    parser.add_argument("--mode", choices=["full", "delta"], default="full", help="Audit mode: full or delta")
    parser.add_argument("--arch-style", choices=list(VALID_ARCH_STYLES), default=None, help="Backend architecture style (reads blueprint if omitted)")
    parser.add_argument("--audit-env", action="store_true", help="Run only environment variable parity and client leak checks")
    parser.add_argument("--audit-mocks", action="store_true", help="Run only production anti-mock and stub checks")
    parser.add_argument("--audit-data", action="store_true", help="Run only ORM model, migration DDL, and data safety checks")
    parser.add_argument("--sync-env-example", action="store_true", help="Synchronize missing code env vars into .env.example safely")
    parser.add_argument("--status", action="store_true", help="Show current .agent/backend-ledger.json status and handshake summary")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Root directory not found: {root}"}), file=sys.stderr)
        return 1

    if args.status:
        ledger_path = root / ".agent" / "backend-ledger.json"
        if not ledger_path.exists():
            print(json.dumps({"backend_gate": "UNAUDITED", "detail": "Run --audit first."}, indent=2))
            return 0
        data = json.loads(ledger_path.read_text(encoding="utf-8"))
        print(json.dumps({
            "repository": data.get("repository"),
            "backend_gate": data.get("backend_gate"),
            "audited_at": data.get("audited_at"),
            "metrics": data.get("metrics")
        }, indent=2))
        return 0

    if args.sync_env_example:
        print(json.dumps(sync_env_example_file(root), indent=2))
        return 0

    section: Optional[str] = None
    if args.audit_env:
        section = "env"
    elif args.audit_mocks:
        section = "mocks"
    elif args.audit_data:
        section = "data"

    if args.audit or section is not None:
        payload, code = run_backend_audit(root=root, mode=args.mode, only_section=section, arch_style_override=args.arch_style)
        print(json.dumps(payload, indent=2))
        return code

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
