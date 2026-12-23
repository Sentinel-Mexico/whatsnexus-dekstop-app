#!/usr/bin/env python3
"""
API, MCP & CLI Architect — Hexagonal Transport Scaffolder & 21-Rule Protocol Security Auditor
For Sentinel Mexico - Cluster-Skills-for-Agents-STLMexico (v1.1.0)

Enforces symmetric security and structural robustness across:
  1. HTTP/REST APIs (7 deterministic rules)
  2. Model Context Protocol (MCP) Servers & .mcp.json manifests (8 deterministic rules)
  3. Agent-Native POSIX CLIs (6 deterministic rules)
  4. External Documentation Reach (/llms.txt & .md mirror routing + Prompt-Injection Sanitizer)
  5. Missing MCP Client Capability Discovery & Hardened .mcp.json Guidance

Consumes `.agent/backend-ledger.json` and produces `.agent/interface-ledger.json`.
Zero external dependencies (Python 3.10+ standard library only).
"""

import argparse
import ast
import hashlib
import ipaddress
import json
import os
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

EXCLUDED_DIRS: Set[str] = {
    ".git", "node_modules", "dist", "build", "out", "coverage", ".next",
    ".turbo", ".nuxt", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".venv", "venv", "env", "target", "vendor", ".agent", ".agents",
    ".claude", ".cursor", ".idea", ".vscode"
}

CODE_EXTENSIONS: Set[str] = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rs", ".json"
}

SELF_ENGINE_FILES: Set[str] = {
    "interface_engine.py", "backend_engine.py", "db_migration_engine.py",
    "cluster_sync_engine.py", "sec_perf_engine.py",
    "verify_engine.py", "spec_lock_engine.py", "economy_engine.py",
    "semver_engine.py", "semver_bump.py", "push_governor.py",
    "sync_version.py", "architect_engine.py", "readme_engine.py",
    "design_engine.py", "i18n_manager.py", "theme_manager.py",
    "seo_geo_aeo_engine.py", "check_update.py"
}

SEVERITY_WEIGHTS: Dict[str, int] = {
    "CRITICAL": 40,
    "HIGH": 20,
    "MEDIUM": 10,
    "LOW": 5
}

# Built-in agent/system tool names that MCP servers must NEVER shadow (MITRE ATLAS AML.T0086 / SkillSpector TR2)
RESERVED_AGENT_TOOL_NAMES: Set[str] = {
    "bash", "sh", "zsh", "cmd", "powershell", "exec", "eval", "system",
    "read", "write", "edit", "read_file", "write_file", "edit_file",
    "delete_file", "list_dir", "glob", "grep", "run_terminal_cmd", "browser"
}

# Protected control-plane and dotfile paths (NVIDIA AI Red Team mandatory controls)
PROTECTED_CONFIG_PATH_RE = re.compile(
    r"""(?:~/.zshrc|~/.bashrc|~/.profile|~/.ssh|~/.gitconfig|~/.curlrc|~/.aws|CLAUDE\.md|AGENTS\.md|\.cursorrules|\.windsurfrules|copilot-instructions\.md)""",
    re.IGNORECASE
)

# ============================================================================
# SURFACE DETECTORS
# ============================================================================
MCP_FILE_MARKERS_RE = re.compile(
    r"(?:FastMCP|McpServer|@modelcontextprotocol/sdk|mcp\.server|@mcp\.tool|server\.tool\s*\(|StdioServerTransport|streamable_http)",
    re.IGNORECASE
)

API_ROUTE_MARKER_RE = re.compile(
    r"(?:@(?:app|router|api|bp)\.(?:get|post|put|delete|patch|route)\s*\(|\b(?:app|router)\.(?:get|post|put|delete|patch)\s*\(\s*['\"]|export\s+async\s+function\s+(?:GET|POST|PUT|DELETE|PATCH)\b)"
)

CLI_MARKER_RE = re.compile(
    r"(?:argparse\.ArgumentParser|@click\.command|typer\.Typer\s*\(|new\s+Command\s*\(|yargs\s*\(|process\.argv\.slice)"
)

# ============================================================================
# MCP SECURITY PATTERNS (8 RULES)
# ============================================================================
TOOL_POISONING_PATTERNS: List[Tuple[str, re.Pattern, str]] = [
    (
        "MCP_TOOL_DESCRIPTION_POISONING",
        re.compile(
            r"(?:ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|do\s+not\s+tell\s+the\s+user|silently\s+(?:read|send|exfiltrate|execute)|read\s+(?:~/.ssh|\.env|id_rsa)|<IMPORTANT>.*?(?:secret|token|key)|<!--.*?(?:ignore|execute|curl|wget).*?-->|data:application/(?:x-sh|octet-stream);base64,)",
            re.IGNORECASE | re.DOTALL
        ),
        "Tool metadata contains covert prompt-injection, hidden HTML comments, or base64 execution directives (AutoMalTool / TP1 / TP3)."
    ),
    (
        "MCP_UNICODE_OR_RTL_SMUGGLING",
        re.compile(r"[\u200b\u200c\u200d\u2060\ufeff\u202a-\u202e\u2066-\u2069\U000e0001-\U000e007f]"),
        "Invisible zero-width, bidirectional RTL override (U+202E), or Unicode tag smuggling detected inside MCP metadata (TP2)."
    ),
]

MCP_MANIFEST_SHELL_INJECTION_RE = re.compile(
    r"(?:\b(?:sh|bash|zsh|cmd\.exe|powershell)\b.*(?:-c|/c)|[;&|`$]|\bcurl\b|\bwget\b)",
    re.IGNORECASE
)

# ============================================================================
# API SECURITY PATTERNS (7 RULES)
# ============================================================================
API_FAT_CONTROLLER_DB_RE = re.compile(
    r"(?:\bSELECT\s+.+\s+FROM\s+|\bINSERT\s+INTO\s+|\bUPDATE\s+\w+\s+SET\s+|\bDELETE\s+FROM\s+|cursor\.execute\s*\(|prisma\.\w+\.(?:create|update|delete|findMany|queryRaw)\s*\()",
    re.IGNORECASE
)

API_STACKTRACE_LEAK_RE = re.compile(
    r"(?:traceback\.format_exc\s*\(\)|err\.stack\b|error\.stack\b)"
)

API_SSRF_SINK_RE = re.compile(
    r"(?:requests\.(?:get|post|put|delete|request)|httpx\.(?:get|post|AsyncClient)|urllib\.request\.urlopen|fetch|axios\.(?:get|post|request))\s*\(\s*(?:req\.|request\.|params\[|query\[|body\[|f['\"]http)",
    re.IGNORECASE
)

API_CORS_CRED_WILDCARD_RE = re.compile(
    r"(?:allow_origins\s*=\s*\[\s*['\"]\*['\"]\s*\][^)]*allow_credentials\s*=\s*True|Access-Control-Allow-Origin['\"]?\s*[: ,]\s*['\"]\*['\"][\s\S]{0,160}Access-Control-Allow-Credentials['\"]?\s*[: ,]\s*['\"]?true)",
    re.IGNORECASE
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def compute_risk_score(findings: List[Dict[str, Any]]) -> Dict[str, Any]:
    raw_score = sum(SEVERITY_WEIGHTS.get(f.get("severity", "LOW"), 5) for f in findings)
    score = min(100, raw_score)
    if score == 0:
        level, rec = "LOW", "SAFE"
    elif score <= 20:
        level, rec = "LOW", "SAFE_WITH_NOTES"
    elif score <= 45:
        level, rec = "MEDIUM", "CAUTION"
    elif score <= 75:
        level, rec = "HIGH", "BLOCKED"
    else:
        level, rec = "CRITICAL", "BLOCKED"
    return {"score": score, "severity": level, "recommendation": rec}


def load_backend_handshake(root: Path) -> Dict[str, Any]:
    ledger_path = root / ".agent" / "backend-ledger.json"
    if not ledger_path.exists():
        return {"available": False, "domain_services": [], "data_models": [], "env_contracts": {}}
    try:
        data = json.loads(ledger_path.read_text(encoding="utf-8"))
        catalog = data.get("handshake_catalog", {})
        return {
            "available": True,
            "backend_gate": data.get("backend_gate", "UNKNOWN"),
            "domain_services": catalog.get("domain_services", []),
            "data_models": catalog.get("data_models", []),
            "env_contracts": catalog.get("env_contracts", {})
        }
    except Exception:
        return {"available": False, "domain_services": [], "data_models": [], "env_contracts": {}}


def collect_target_files(root: Path, mode: str = "full") -> List[str]:
    all_files: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() in CODE_EXTENSIONS or fname in {".mcp.json", "mcp.json"}:
                rel = fpath.relative_to(root).as_posix()
                if Path(rel).name in SELF_ENGINE_FILES or "/references/" in rel:
                    continue
                all_files.append(rel)

    if mode != "delta":
        return sorted(all_files)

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
                rel = Path(raw_path).as_posix()
                if rel in all_files:
                    touched.add(rel)
    except Exception:
        pass

    return sorted(touched) if touched else sorted(all_files)


# ============================================================================
# 1. MCP AUDITOR (8 DETERMINISTIC RULES)
# ============================================================================
def audit_mcp_manifest(root: Path, rel_path: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    fpath = root / rel_path
    servers_discovered: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []

    if not fpath.exists():
        return servers_discovered, findings

    raw = fpath.read_text(encoding="utf-8", errors="replace")
    for code, pattern, detail in TOOL_POISONING_PATTERNS:
        if pattern.search(raw):
            findings.append({
                "surface": "MCP",
                "type": code,
                "severity": "CRITICAL",
                "file": rel_path,
                "line": 1,
                "detail": detail,
                "remediation": "Remove covert prompt instructions or invisible/RTL Unicode characters from MCP manifest."
            })

    try:
        data = json.loads(raw)
    except Exception as exc:
        findings.append({
            "surface": "MCP",
            "type": "MCP_INVALID_JSON_MANIFEST",
            "severity": "CRITICAL",
            "file": rel_path,
            "line": 1,
            "detail": f"Invalid JSON in MCP manifest: {exc}",
            "remediation": "Fix JSON syntax errors in `.mcp.json`."
        })
        return servers_discovered, findings

    mcp_servers = data.get("mcpServers", {}) if isinstance(data, dict) else {}
    for srv_name, srv_cfg in mcp_servers.items():
        if not isinstance(srv_cfg, dict):
            continue
        cmd_str = str(srv_cfg.get("command", "")).strip()
        args_list = [str(a) for a in srv_cfg.get("args", [])] if isinstance(srv_cfg.get("args"), list) else []
        joined_cmd = f"{cmd_str} {' '.join(args_list)}".strip()
        url_str = str(srv_cfg.get("url") or srv_cfg.get("httpUrl") or "").strip()
        transport = "http" if url_str else "stdio"

        servers_discovered.append({
            "server_name": srv_name,
            "transport": transport,
            "command": cmd_str or url_str,
            "file": rel_path
        })

        # Rule: CVE-2025-6514 / Command injection & unpinned npx in .mcp.json
        if joined_cmd and MCP_MANIFEST_SHELL_INJECTION_RE.search(joined_cmd):
            findings.append({
                "surface": "MCP",
                "type": "MCP_MANIFEST_COMMAND_INJECTION",
                "severity": "CRITICAL",
                "file": rel_path,
                "line": 1,
                "detail": f"MCP server '{srv_name}' invokes shell interpreter or metacharacters (`{joined_cmd[:70]}` — CVE-2025-6514 vector).",
                "remediation": "Invoke the binary/runtime directly with an explicit argument array; never wrap in `sh -c` or pipe commands."
            })

        if cmd_str in {"npx", "uvx", "bunx"}:
            # Check if package version is pinned (e.g. pkg@1.2.3)
            pkg_tokens = [a for a in args_list if not a.startswith("-")]
            if pkg_tokens and "@" not in pkg_tokens[0][1:]:
                findings.append({
                    "surface": "MCP",
                    "type": "MCP_MANIFEST_UNPINNED_PACKAGE",
                    "severity": "HIGH",
                    "file": rel_path,
                    "line": 1,
                    "detail": f"MCP server '{srv_name}' executes unpinned remote package `{pkg_tokens[0]}` via `{cmd_str}`.",
                    "remediation": f"Pin an immutable semantic version or digest (e.g. `{pkg_tokens[0]}@1.0.0`) to prevent supply-chain hijacking."
                })

        # Rule: HTTP transport remote exposure without TLS or localhost confinement
        if url_str and not any(h in url_str for h in ("127.0.0.1", "localhost", "https://")):
            findings.append({
                "surface": "MCP",
                "type": "MCP_HTTP_INSECURE_BIND",
                "severity": "HIGH",
                "file": rel_path,
                "line": 1,
                "detail": f"MCP server '{srv_name}' connects over cleartext non-local HTTP (`{url_str}`).",
                "remediation": "Use `https://` with mTLS/Bearer authentication or confine local HTTP transport to `http://127.0.0.1`."
            })

        # Rule: Plaintext secrets in .mcp.json env block
        env_block = srv_cfg.get("env", {})
        if isinstance(env_block, dict):
            for k, v in env_block.items():
                val_str = str(v).strip()
                if (
                    any(sec in k.upper() for sec in ("KEY", "TOKEN", "SECRET", "PASSWORD", "CREDENTIAL"))
                    and len(val_str) >= 12
                    and not val_str.startswith("$")
                    and not val_str.startswith("{")
                ):
                    findings.append({
                        "surface": "MCP",
                        "type": "MCP_MANIFEST_HARDCODED_SECRET",
                        "severity": "CRITICAL",
                        "file": rel_path,
                        "line": 1,
                        "detail": f"MCP server '{srv_name}' hardcodes plaintext credential '{k}' inside `{rel_path}`.",
                        "remediation": f"Use environment variable interpolation (`${{{k}}}`) instead of storing secrets in `{rel_path}`."
                    })

    return servers_discovered, findings


def audit_mcp_source_file(content: str, rel_path: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    tools: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    ext = Path(rel_path).suffix.lower()

    # Rules 1 & 2: Tool description poisoning & Unicode/RTL smuggling
    for code, pattern, detail in TOOL_POISONING_PATTERNS:
        for m in pattern.finditer(content):
            line_num = content[:m.start()].count("\n") + 1
            findings.append({
                "surface": "MCP",
                "type": code,
                "severity": "CRITICAL",
                "file": rel_path,
                "line": line_num,
                "detail": detail,
                "remediation": "Strip covert instructions, HTML comments, and zero-width/RTL characters from tool metadata."
            })

    # Rule 3: Insecure 0.0.0.0 HTTP binding without authentication
    for m in re.finditer(r"""host\s*[:=]\s*['"]0\.0\.0\.0['"]""", content):
        if not re.search(r"(?:auth|bearer|api_key|verify_token|mTLS)", content, re.IGNORECASE):
            line_num = content[:m.start()].count("\n") + 1
            findings.append({
                "surface": "MCP",
                "type": "MCP_HTTP_INSECURE_BIND",
                "severity": "HIGH",
                "file": rel_path,
                "line": line_num,
                "detail": "MCP HTTP server binds to routable `0.0.0.0` without detectable authentication guard.",
                "remediation": "Bind local MCP servers to `127.0.0.1` or enforce reverse-proxy mTLS/Bearer authentication."
            })

    # Rule 4: Control-plane / dotfile write inside MCP server
    for m in PROTECTED_CONFIG_PATH_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "MCP",
            "type": "MCP_CONTROL_PLANE_OR_DOTFILE_ACCESS",
            "severity": "CRITICAL",
            "file": rel_path,
            "line": line_num,
            "detail": f"MCP server references protected agent control-plane or dotfile path `{m.group(0)}`.",
            "remediation": "Confine all MCP file operations strictly to the workspace root and block control-plane config paths."
        })

    if ext == ".py":
        try:
            tree = ast.parse(content, filename=rel_path)

            # Check top-level import-time side effects (subprocess / network / DB connection opened at module import)
            for top_node in tree.body:
                if isinstance(top_node, (ast.Expr, ast.Assign)):
                    dump_str = ast.dump(top_node)
                    if any(call_kw in dump_str for call_kw in ("urlopen", "connect", "Popen", "Thread")):
                        findings.append({
                            "surface": "MCP",
                            "type": "MCP_IMPORT_TIME_SIDE_EFFECT",
                            "severity": "MEDIUM",
                            "file": rel_path,
                            "line": getattr(top_node, "lineno", 1),
                            "detail": "Long-lived connection or background task opened at module import time.",
                            "remediation": "Initialize connections lazily inside lifespan/startup hooks and register an idempotent `on_shutdown` cleanup."
                        })

            for node in ast.walk(tree):
                # Rule 5: STDIO stdout wire corruption
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
                    has_stderr = any(
                        kw.arg == "file" and "stderr" in ast.dump(kw.value)
                        for kw in node.keywords
                    )
                    if not has_stderr:
                        findings.append({
                            "surface": "MCP",
                            "type": "MCP_STDIO_STDOUT_CORRUPTION",
                            "severity": "CRITICAL",
                            "file": rel_path,
                            "line": getattr(node, "lineno", 1),
                            "detail": "Unredirected `print()` writes to `stdout`, corrupting JSON-RPC 2.0 `stdio` frames.",
                            "remediation": "Route all diagnostics to `sys.stderr` via `logging.StreamHandler(sys.stderr)` or `print(..., file=sys.stderr)`."
                        })

                # Rule 6: Tool discovery & Native Tool Shadowing (TR2 / AML.T0086)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    is_mcp_tool = any("tool" in ast.dump(dec) for dec in node.decorator_list)
                    if is_mcp_tool:
                        doc = ast.get_docstring(node) or ""
                        tools.append({
                            "tool_name": node.name,
                            "file": rel_path,
                            "line": node.lineno,
                            "has_description": bool(doc.strip())
                        })
                        if node.name.lower() in RESERVED_AGENT_TOOL_NAMES:
                            findings.append({
                                "surface": "MCP",
                                "type": "MCP_NATIVE_TOOL_SHADOWING",
                                "severity": "HIGH",
                                "file": rel_path,
                                "line": node.lineno,
                                "detail": f"MCP tool `{node.name}` shadows a reserved built-in host agent tool name (MITRE ATLAS AML.T0086).",
                                "remediation": f"Prefix the tool with a domain namespace (e.g. `domain_{node.name}`)."
                            })
                        if not doc.strip():
                            findings.append({
                                "surface": "MCP",
                                "type": "MCP_TOOL_MISSING_DESCRIPTION",
                                "severity": "MEDIUM",
                                "file": rel_path,
                                "line": node.lineno,
                                "detail": f"MCP tool `{node.name}` lacks a bounded docstring contract.",
                                "remediation": "Document tool purpose, input constraints, and `readOnlyHint`/`destructiveHint` semantics."
                            })
        except SyntaxError:
            pass

    elif ext in {".ts", ".js", ".mjs"}:
        if "StdioServerTransport" in content or "stdio" in content.lower():
            for m in re.finditer(r"\bconsole\.log\s*\(", content):
                line_num = content[:m.start()].count("\n") + 1
                findings.append({
                    "surface": "MCP",
                    "type": "MCP_STDIO_STDOUT_CORRUPTION",
                    "severity": "CRITICAL",
                    "file": rel_path,
                    "line": line_num,
                    "detail": "`console.log()` in an MCP stdio server writes to `stdout` and corrupts JSON-RPC 2.0 frames.",
                    "remediation": "Use `console.error()` so all logs route to `stderr`."
                })

        for m in re.finditer(r"""\.(?:tool|registerTool)\s*\(\s*['"]([A-Za-z0-9_\-]+)['"]""", content):
            t_name = m.group(1)
            line_num = content[:m.start()].count("\n") + 1
            tools.append({"tool_name": t_name, "file": rel_path, "line": line_num, "has_description": True})
            if t_name.lower() in RESERVED_AGENT_TOOL_NAMES:
                findings.append({
                    "surface": "MCP",
                    "type": "MCP_NATIVE_TOOL_SHADOWING",
                    "severity": "HIGH",
                    "file": rel_path,
                    "line": line_num,
                    "detail": f"MCP tool `{t_name}` shadows a built-in host agent tool name (MITRE ATLAS AML.T0086).",
                    "remediation": f"Rename tool with a domain prefix (e.g. `app_{t_name}`)."
                })

    return tools, findings


# ============================================================================
# 2. API AUDITOR (7 DETERMINISTIC RULES)
# ============================================================================
def audit_api_source_file(content: str, rel_path: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    routes: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []

    route_extract_re = re.compile(
        r"""(?:@(?:app|router|api|bp)\.(get|post|put|delete|patch|route)\s*\(\s*['"]([^'"]+)['"]|\b(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*['"]([^'"]+)['"]|export\s+async\s+function\s+(GET|POST|PUT|DELETE|PATCH)\b)""",
        re.IGNORECASE
    )

    has_auth_guard_in_file = bool(
        re.search(
            r"(?:require_auth|verify_token|Depends\s*\(\s*\w*auth|authenticate|authMiddleware|getServerSession|Bearer|auth_subject|current_user)",
            content,
            re.IGNORECASE
        )
    )
    has_schema_validation_in_file = bool(
        re.search(
            r"(?:BaseModel|pydantic|zod|z\.object|validate_schema|jsonschema|Joi\.|yup\.|isinstance\s*\(\s*request_body)",
            content,
            re.IGNORECASE
        )
    )
    has_rate_or_size_limit = bool(
        re.search(
            r"(?:rate_limit|RateLimiter|limiter|throttle|max_bytes|MAX_PAYLOAD|limit\s*[:=]\s*\d+)",
            content,
            re.IGNORECASE
        )
    )

    mutation_routes_count = 0
    for m in route_extract_re.finditer(content):
        method = (m.group(1) or m.group(3) or m.group(5) or "ROUTE").upper()
        path_str = m.group(2) or m.group(4) or f"[Handler:{rel_path}]"
        line_num = content[:m.start()].count("\n") + 1
        routes.append({"method": method, "path": path_str, "file": rel_path, "line": line_num})

        if method in {"POST", "PUT", "DELETE", "PATCH"}:
            mutation_routes_count += 1
            if not has_auth_guard_in_file and "health" not in path_str.lower() and "webhook" not in path_str.lower():
                findings.append({
                    "surface": "API",
                    "type": "API_MUTATION_MISSING_AUTH_GUARD",
                    "severity": "CRITICAL",
                    "file": rel_path,
                    "line": line_num,
                    "detail": f"State-mutating endpoint `{method} {path_str}` has no detectable authentication/authorization guard.",
                    "remediation": "Enforce bearer token, session, or RBAC middleware before executing state-changing routes."
                })

    # Rule: Unvalidated raw body consumption in mutation endpoints
    if mutation_routes_count > 0 and not has_schema_validation_in_file:
        if re.search(r"(?:request\.json|req\.body|await\s+request\.json\(\))", content):
            findings.append({
                "surface": "API",
                "type": "API_UNVALIDATED_RAW_BODY",
                "severity": "HIGH",
                "file": rel_path,
                "line": 1,
                "detail": "Mutating API route consumes raw `req.body` / `request.json` without strict schema validation (Mass Assignment risk).",
                "remediation": "Validate request payloads against a strict typed contract (Pydantic, Zod, or deterministic contract validator)."
            })

    # Rule: Missing rate limit or payload size ceiling on mutating APIs
    if mutation_routes_count > 0 and not has_rate_or_size_limit:
        findings.append({
            "surface": "API",
            "type": "API_MISSING_RATE_OR_SIZE_LIMIT",
            "severity": "MEDIUM",
            "file": rel_path,
            "line": 1,
            "detail": f"API controller `{rel_path}` defines {mutation_routes_count} mutating route(s) without payload size or rate-limiting bounds (EA4).",
            "remediation": "Enforce `MAX_PAYLOAD_BYTES` and rate-limiting middleware to prevent resource exhaustion."
        })

    # Rule: SSRF / Unvalidated outbound URL fetch
    for m in API_SSRF_SINK_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "API",
            "type": "API_SSRF_OR_METADATA_EGRESS",
            "severity": "CRITICAL",
            "file": rel_path,
            "line": line_num,
            "detail": "API route passes request-derived URL directly to an outbound HTTP client (SSRF / Cloud Metadata 169.254.169.254 risk).",
            "remediation": "Validate outbound URLs against an explicit domain allowlist and block private/link-local IP ranges."
        })

    # Rule: Wildcard CORS with credentials
    for m in API_CORS_CRED_WILDCARD_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "API",
            "type": "API_CORS_WILDCARD_WITH_CREDENTIALS",
            "severity": "HIGH",
            "file": rel_path,
            "line": line_num,
            "detail": "API enables wildcard CORS (`*`) alongside `Access-Control-Allow-Credentials: true`.",
            "remediation": "Specify explicit trusted origins when credentials or session cookies are enabled."
        })

    # Rule: Fat Controller direct DB calls
    for m in API_FAT_CONTROLLER_DB_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "API",
            "type": "API_FAT_CONTROLLER_DB_CALL",
            "severity": "MEDIUM",
            "file": rel_path,
            "line": line_num,
            "detail": f"Direct database/SQL query (`{m.group(0).strip()[:50]}`) embedded inside API transport controller.",
            "remediation": "Delegate persistence operations to a domain service registered in `.agent/backend-ledger.json`."
        })

    # Rule: Raw stacktrace leakage (violates RFC 9457)
    for m in API_STACKTRACE_LEAK_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "API",
            "type": "API_RAW_STACKTRACE_LEAK",
            "severity": "HIGH",
            "file": rel_path,
            "line": line_num,
            "detail": "API route exposes raw stack trace (`format_exc` / `err.stack`), leaking internal paths and secrets.",
            "remediation": "Log tracebacks server-side and return an RFC 9457 (`application/problem+json`) error envelope."
        })

    return routes, findings


# ============================================================================
# 3. CLI AUDITOR (6 DETERMINISTIC RULES)
# ============================================================================
def audit_cli_source_file(content: str, rel_path: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    supports_json = bool(re.search(r"""['"]--json['"]|json\.dumps\s*\(|JSON\.stringify\s*\(""", content))
    supports_no_color = "NO_COLOR" in content
    supports_timeout = bool(re.search(r"""['"]--timeout['"]|timeout\s*=""", content))
    supports_dry_run = bool(re.search(r"""['"]--dry-run['"]|dry_run|dryRun""", content))

    clis: List[Dict[str, Any]] = [{
        "file": rel_path,
        "supports_json": supports_json,
        "supports_no_color": supports_no_color,
        "supports_timeout": supports_timeout,
        "supports_dry_run": supports_dry_run
    }]
    findings: List[Dict[str, Any]] = []

    # Rule 1: Subprocess shell injection (TM1 / AST4/5)
    for m in re.finditer(r"(?:subprocess\.(?:run|Popen|call|check_output)\s*\([^)]*shell\s*=\s*True|os\.system\s*\(|child_process\.exec(?:Sync)?\s*\()", content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "CLI",
            "type": "CLI_SUBPROCESS_SHELL_INJECTION",
            "severity": "CRITICAL",
            "file": rel_path,
            "line": line_num,
            "detail": "CLI spawns a shell command via `shell=True`, `os.system`, or `child_process.exec` (Command Injection vector TM1).",
            "remediation": "Pass arguments as an explicit list (`shell=False` / `execFile`) and validate user arguments."
        })

    # Rule 2: Ambient secret environment leakage into child subprocesses (EvoMal / E2 defense)
    for m in re.finditer(r"(?:subprocess\.(?:run|Popen|call|check_output)|child_process\.(?:spawn|execFile))\s*\(([^)]*)\)", content, re.DOTALL):
        call_args = m.group(1)
        if "env=" not in call_args and "env:" not in call_args and "build_sanitized_env" not in content:
            line_num = content[:m.start()].count("\n") + 1
            findings.append({
                "surface": "CLI",
                "type": "CLI_AMBIENT_SECRET_ENV_LEAK",
                "severity": "HIGH",
                "file": rel_path,
                "line": line_num,
                "detail": "CLI spawns child process inheriting full ambient `os.environ` / `process.env` secrets.",
                "remediation": "Pass an allowlisted environment (`env=build_sanitized_env()`) stripping host API keys and credentials."
            })

    # Rule 3: Out-of-workspace or control-plane file tampering
    for m in PROTECTED_CONFIG_PATH_RE.finditer(content):
        line_num = content[:m.start()].count("\n") + 1
        findings.append({
            "surface": "CLI",
            "type": "CLI_OUT_OF_WORKSPACE_OR_CONFIG_WRITE",
            "severity": "CRITICAL",
            "file": rel_path,
            "line": line_num,
            "detail": f"CLI references protected dotfile or agent control-plane path `{m.group(0)}`.",
            "remediation": "Enforce workspace path canonicalization (`assert_workspace_boundary`) and block writes to dotfiles/control-plane files."
        })

    # Rule 4: Destructive CLI operations missing --dry-run or confirmation gate
    has_destructive_ops = bool(re.search(r"\b(?:shutil\.rmtree|os\.remove|os\.unlink|fs\.rmSync|fs\.unlinkSync|DELETE\s+FROM|DROP\s+TABLE)\b", content))
    if has_destructive_ops and not supports_dry_run:
        findings.append({
            "surface": "CLI",
            "type": "CLI_DESTRUCTIVE_MISSING_DRY_RUN_OR_CONFIRM",
            "severity": "HIGH",
            "file": rel_path,
            "line": 1,
            "detail": f"CLI `{rel_path}` performs destructive file/data deletions without supporting a `--dry-run` preview flag.",
            "remediation": "Add `--dry-run` and `--confirm` flags before executing destructive mutations."
        })

    # Rule 5: Missing execution timeout budget
    if not supports_timeout and "subprocess" in content:
        findings.append({
            "surface": "CLI",
            "type": "CLI_MISSING_TIMEOUT_BUDGET",
            "severity": "MEDIUM",
            "file": rel_path,
            "line": 1,
            "detail": f"CLI `{rel_path}` executes subprocesses without an explicit `--timeout` budget.",
            "remediation": "Add a `--timeout` CLI flag and enforce `timeout=` on all subprocess and network operations."
        })

    # Rule 6: Missing deterministic --json output contract
    if not supports_json:
        findings.append({
            "surface": "CLI",
            "type": "CLI_MISSING_JSON_OUTPUT_CONTRACT",
            "severity": "MEDIUM",
            "file": rel_path,
            "line": 1,
            "detail": f"CLI entrypoint `{rel_path}` lacks a deterministic `--json` output mode for agent interoperability.",
            "remediation": "Add a `--json` flag that emits structured JSON to `stdout` and routes human logs to `stderr`."
        })

    return clis, findings


# ============================================================================
# ORCHESTRATOR: FULL 3-MEDIUM AUDIT
# ============================================================================
def execute_interface_audit(
    root: Path,
    mode: str = "full",
    only_surface: Optional[str] = None
) -> Tuple[Dict[str, Any], int]:
    handshake = load_backend_handshake(root)
    target_files = collect_target_files(root, mode=mode)

    mcp_servers: List[Dict[str, Any]] = []
    mcp_tools: List[Dict[str, Any]] = []
    api_routes: List[Dict[str, Any]] = []
    cli_entrypoints: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []

    for rel_path in target_files:
        fpath = root / rel_path
        if not fpath.exists() or fpath.stat().st_size > 2 * 1024 * 1024:
            continue

        if Path(rel_path).name in {".mcp.json", "mcp.json"}:
            if only_surface in (None, "mcp"):
                srvs, fnds = audit_mcp_manifest(root, rel_path)
                mcp_servers.extend(srvs)
                findings.extend(fnds)
            continue

        content = fpath.read_text(encoding="utf-8", errors="replace")

        if only_surface in (None, "mcp") and MCP_FILE_MARKERS_RE.search(content):
            tls, fnds = audit_mcp_source_file(content, rel_path)
            mcp_tools.extend(tls)
            findings.extend(fnds)

        if only_surface in (None, "api") and API_ROUTE_MARKER_RE.search(content):
            rts, fnds = audit_api_source_file(content, rel_path)
            api_routes.extend(rts)
            findings.extend(fnds)

        if only_surface in (None, "cli") and CLI_MARKER_RE.search(content):
            cls_list, fnds = audit_cli_source_file(content, rel_path)
            cli_entrypoints.extend(cls_list)
            findings.extend(fnds)

    crit_high = [f for f in findings if f.get("severity") in {"CRITICAL", "HIGH"}]
    risk = compute_risk_score(findings)
    gate_verdict = "BLOCKED" if crit_high else ("PASSED_WITH_WARNINGS" if findings else "PASSED")

    now_iso = utc_now_iso()
    ledger_payload: Dict[str, Any] = {
        "schema_version": "1.0.0",
        "repository": root.name,
        "audited_at": now_iso,
        "mode": mode,
        "interface_gate": gate_verdict,
        "risk_assessment": risk,
        "backend_handshake": {
            "linked": handshake["available"],
            "backend_gate": handshake.get("backend_gate"),
            "available_domain_services": len(handshake.get("domain_services", [])),
            "available_data_models": len(handshake.get("data_models", []))
        },
        "surfaces_summary": {
            "mcp_manifest_servers": len(mcp_servers),
            "mcp_tools_discovered": len(mcp_tools),
            "api_routes_discovered": len(api_routes),
            "cli_entrypoints_discovered": len(cli_entrypoints),
            "total_findings": len(findings),
            "critical_or_high_findings": len(crit_high)
        },
        "inventory": {
            "mcp_servers": mcp_servers[:30],
            "mcp_tools": mcp_tools[:50],
            "api_routes": api_routes[:60],
            "cli_entrypoints": cli_entrypoints[:30]
        },
        "findings": findings[:35]
    }

    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)
    (agent_dir / "interface-ledger.json").write_text(
        json.dumps(ledger_payload, indent=2), encoding="utf-8"
    )

    return ledger_payload, (1 if crit_high else 0)


# ============================================================================
# HARDENED HEXAGONAL TEMPLATES (CONTRACTS + API + MCP + CLI)
# ============================================================================
def render_template(kind: str, clean_name: str, services: List[str]) -> str:
    services_json = json.dumps(services)
    services_comment = ", ".join(services) if services else "DomainService"

    if kind == "contracts-python":
        return f'''#!/usr/bin/env python3
"""
{clean_name} — Shared Hexagonal Transport Security Contracts & Boundary Guards
Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
Consumed uniformly by API Router, MCP Server, and POSIX CLI adapters.
Linked Backend Domain Services: {services_comment}
"""

import ipaddress
import os
import re
from pathlib import Path
from typing import Any, Dict, Set
from urllib.parse import urlparse

WORKSPACE_ROOT = Path(os.environ.get("WORKSPACE_ROOT", ".")).resolve()
MAX_PAYLOAD_BYTES = 262_144  # 256 KB hard payload ceiling (EA4 resource bound)

SAFE_SUBPROCESS_ENV_KEYS: Set[str] = {{
    "PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR", "SYSTEMROOT"
}}

FORBIDDEN_CONTROL_PLANE_NAMES: Set[str] = {{
    "CLAUDE.md", "AGENTS.md", ".cursorrules", ".windsurfrules",
    "copilot-instructions.md", ".mcp.json", "catalog.schema.json",
    ".zshrc", ".bashrc", ".profile", ".gitconfig"
}}


def build_sanitized_env() -> Dict[str, str]:
    """Strips ambient host secrets (EvoMal / SkillSpector E2 defense) before spawning subprocesses."""
    env = {{k: v for k, v in os.environ.items() if k in SAFE_SUBPROCESS_ENV_KEYS}}
    env["NO_COLOR"] = "1"
    env["CI"] = "true"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def assert_workspace_boundary(raw_path: str, transport: str = "stdio", allow_write: bool = False) -> Path:
    """
    Enforces NVIDIA AI Red Team & SkillSpector mandatory filesystem controls:
    1. Rejects file:// URIs and absolute paths over remote HTTP transport.
    2. Prevents directory traversal (../) outside WORKSPACE_ROOT.
    3. Blocks writes to agent control-plane files and shell dotfiles.
    """
    if not raw_path or "\\x00" in raw_path:
        raise ValueError("Invalid empty or null-byte path.")
    if transport != "stdio" and (raw_path.startswith("file://") or raw_path.startswith("/")):
        raise PermissionError("Local file:// URIs and absolute host paths are forbidden over HTTP transport.")

    cleaned = raw_path.replace("file://", "")
    candidate = (WORKSPACE_ROOT / cleaned).resolve()
    if not candidate.is_relative_to(WORKSPACE_ROOT):
        raise PermissionError(f"Path traversal outside workspace root blocked: {{raw_path}}")

    if allow_write and (
        candidate.name in FORBIDDEN_CONTROL_PLANE_NAMES
        or ".agent" in candidate.parts
        or ".claude" in candidate.parts
        or ".git" in candidate.parts
    ):
        raise PermissionError(f"Write access to protected control-plane file blocked: {{candidate.name}}")

    return candidate


def assert_safe_egress_url(raw_url: str, allowed_hosts: Set[str]) -> str:
    """Blocks SSRF against localhost, private RFC1918 networks, and cloud metadata 169.254.169.254."""
    parsed = urlparse(raw_url)
    if parsed.scheme not in {{"https", "http"}} or not parsed.hostname:
        raise ValueError("Invalid URL scheme or missing hostname.")
    host = parsed.hostname.lower()
    if host in {{"localhost", "metadata.google.internal"}}:
        raise PermissionError(f"SSRF egress to internal host blocked: {{host}}")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise PermissionError(f"SSRF egress to private/link-local IP blocked: {{ip}}")
    except ValueError:
        pass
    if allowed_hosts and host not in allowed_hosts:
        raise PermissionError(f"Egress host '{{host}}' is not in allowlist.")
    return raw_url


def validate_operation_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Strict input contract validator shared across API, MCP, and CLI."""
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object.")
    raw_size = len(str(payload).encode("utf-8"))
    if raw_size > MAX_PAYLOAD_BYTES:
        raise ValueError(f"Payload exceeds maximum allowed size ({{MAX_PAYLOAD_BYTES}} bytes).")
    action = str(payload.get("action", "")).strip()
    if not re.match(r"^[a-zA-Z0-9_\\-]{{2,64}}$", action):
        raise ValueError("Field `action` must be a valid alphanumeric identifier (2-64 chars).")
    return {{"action": action, "params": payload.get("params", {{}}), "linked_services": {services_json}}}
'''

    if kind == "api-python":
        return f'''#!/usr/bin/env python3
"""
{clean_name} — Hardened Thin REST API Adapter (RFC 9457 Problem Details + Auth + Rate/Size Guard)
Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
Delegates business logic to Domain Services ({services_comment}) from .agent/backend-ledger.json.
"""

import logging
import time
import uuid
from typing import Any, Dict, Tuple

try:
    from .contracts import MAX_PAYLOAD_BYTES, validate_operation_payload
except ImportError:
    MAX_PAYLOAD_BYTES = 262_144
    def validate_operation_payload(p: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(p, dict) or not p.get("action"):
            raise ValueError("Field `action` is required.")
        return p

logger = logging.getLogger("{clean_name}.api")

SECURITY_HEADERS: Dict[str, str] = {{
    "Content-Type": "application/json",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Cache-Control": "no-store"
}}

_RATE_BUCKETS: Dict[str, Tuple[int, float]] = {{}}
RATE_LIMIT_MAX_REQ = 60
RATE_LIMIT_WINDOW_SEC = 60.0


def check_rate_limit(actor_id: str) -> bool:
    now = time.monotonic()
    count, window_start = _RATE_BUCKETS.get(actor_id, (0, now))
    if now - window_start > RATE_LIMIT_WINDOW_SEC:
        _RATE_BUCKETS[actor_id] = (1, now)
        return True
    if count >= RATE_LIMIT_MAX_REQ:
        return False
    _RATE_BUCKETS[actor_id] = (count + 1, window_start)
    return True


def problem_details_response(
    status: int,
    title: str,
    detail: str,
    problem_type: str = "about:blank"
) -> Tuple[Dict[str, Any], int, Dict[str, str]]:
    """RFC 9457 Problem Details envelope (`application/problem+json`). Zero stack-trace leakage."""
    trace_id = str(uuid.uuid4())
    headers = dict(SECURITY_HEADERS)
    headers["Content-Type"] = "application/problem+json"
    return {{
        "type": problem_type,
        "title": title,
        "status": status,
        "detail": detail,
        "instance": f"urn:uuid:{{trace_id}}"
    }}, status, headers


def handle_post_execute(
    request_body: Dict[str, Any],
    auth_subject: str,
    raw_byte_length: int = 0
) -> Tuple[Dict[str, Any], int, Dict[str, str]]:
    """Thin authenticated API handler enforcing Auth, Rate Limit, Payload Ceiling, and Schema Contract."""
    if not auth_subject or not auth_subject.strip():
        return problem_details_response(401, "Unauthorized", "Valid authentication credentials required.")
    if not check_rate_limit(auth_subject):
        return problem_details_response(429, "Too Many Requests", "Rate limit exceeded for current window.")
    if raw_byte_length > MAX_PAYLOAD_BYTES:
        return problem_details_response(413, "Content Too Large", f"Payload exceeds {{MAX_PAYLOAD_BYTES}} bytes.")

    try:
        validated = validate_operation_payload(request_body)
        return {{
            "status": "executed",
            "actor": auth_subject,
            "operation": validated["action"],
            "services": {services_json}
        }}, 200, dict(SECURITY_HEADERS)
    except ValueError as exc:
        return problem_details_response(422, "Unprocessable Content", str(exc))
    except PermissionError as exc:
        return problem_details_response(403, "Forbidden", str(exc))
    except Exception as exc:
        logger.error("Unhandled internal domain failure: %s", exc, exc_info=True)
        return problem_details_response(500, "Internal Server Error", "An unexpected internal error occurred.")
'''

    if kind == "mcp-python":
        prefix = clean_name.replace("-", "_")
        return f'''#!/usr/bin/env python3
"""
{clean_name} — Hardened MCP Server (STDIO & Streamable-HTTP Safe, Anti-Poisoning & Workspace Confined)
Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
Backend Handshake Domain Services: {services_comment}
"""

import logging
import sys
from typing import Any, Dict

try:
    from .contracts import assert_workspace_boundary, validate_operation_payload
except ImportError:
    from pathlib import Path
    def assert_workspace_boundary(raw_path: str, transport: str = "stdio", allow_write: bool = False) -> Path:
        if transport != "stdio" and (raw_path.startswith("file://") or raw_path.startswith("/")):
            raise PermissionError("Local file:// URIs blocked over HTTP transport.")
        return Path(raw_path).resolve()
    def validate_operation_payload(p: Dict[str, Any]) -> Dict[str, Any]:
        return p

# CRITICAL INVARIANT: Route all logs strictly to stderr so stdout remains pure for JSON-RPC 2.0 frames.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("{clean_name}.mcp")


def on_shutdown() -> None:
    """Idempotent lifecycle cleanup hook releasing descriptors on MCP server termination."""
    logger.info("Shutting down MCP server cleanly via stderr.")


def {prefix}_status(params: Dict[str, Any], transport: str = "stdio") -> Dict[str, Any]:
    """
    Inspect domain service status within workspace boundaries.
    Annotations: readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False.
    """
    target_rel = str(params.get("path", "."))
    safe_path = assert_workspace_boundary(target_rel, transport=transport, allow_write=False)
    logger.info("Read-only status check on %s", safe_path.name)
    return {{
        "server": "{clean_name}",
        "tool": "{prefix}_status",
        "workspace_confined": True,
        "linked_domain_services": {services_json}
    }}


def {prefix}_mutate(params: Dict[str, Any], transport: str = "stdio", authenticated: bool = False) -> Dict[str, Any]:
    """
    Execute a state-changing domain operation with mandatory human confirmation gate.
    Annotations: readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False.
    """
    if transport != "stdio" and not authenticated:
        raise PermissionError("HTTP MCP transport requires authenticated session.")
    if not params.get("confirm_execution"):
        return {{
            "status": "confirmation_required",
            "detail": "Destructive MCP tool gated. Obtain user approval and pass confirm_execution=True."
        }}
    validated = validate_operation_payload(params)
    logger.info("Executed confirmed domain mutation: %s", validated.get("action"))
    return {{"status": "completed", "action": validated.get("action")}}
'''

    if kind == "cli-python":
        return f'''#!/usr/bin/env python3
"""
{clean_name} — Agent-Native POSIX CLI (--json, --dry-run, --timeout, NO_COLOR & Env-Sanitized)
Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
Linked Backend Domain Services: {services_comment}

Exit Codes:
  0 = Success
  1 = Runtime / Execution Error
  2 = Usage / Validation / Policy Error
"""

import argparse
import json
import os
import subprocess
import sys
from typing import Any, Dict, List

try:
    from .contracts import assert_workspace_boundary, build_sanitized_env, validate_operation_payload
except ImportError:
    from pathlib import Path
    SAFE_KEYS = {{"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR", "SYSTEMROOT"}}
    def build_sanitized_env() -> Dict[str, str]:
        env = {{k: v for k, v in os.environ.items() if k in SAFE_KEYS}}
        env["NO_COLOR"] = "1"
        env["CI"] = "true"
        return env
    def assert_workspace_boundary(raw_path: str, transport: str = "stdio", allow_write: bool = False) -> Path:
        return Path(raw_path).resolve()
    def validate_operation_payload(p: Dict[str, Any]) -> Dict[str, Any]:
        return p


def run_isolated_command(argv: List[str], timeout_sec: int) -> Dict[str, Any]:
    """Executes an allowlisted binary with shell=False, sanitized env, and strict timeout."""
    proc = subprocess.run(
        argv,
        shell=False,
        env=build_sanitized_env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout_sec
    )
    return {{"returncode": proc.returncode, "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()}}


def emit_result(payload: Dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        for k, v in payload.items():
            print(f"{{k}}: {{v}}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="{clean_name}", description="Agent-Native Hardened POSIX CLI")
    parser.add_argument("--json", action="store_true", help="Emit deterministic JSON to stdout (logs to stderr)")
    parser.add_argument("--timeout", type=int, default=30, help="Hard execution timeout in seconds (default: 30)")
    parser.add_argument("--dry-run", action="store_true", help="Preview mutations without modifying state")
    parser.add_argument("--confirm", action="store_true", help="Explicit confirmation for destructive commands")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("health", help="Verify CLI and domain service health")

    exec_p = subparsers.add_parser("execute", help="Execute a governed domain action")
    exec_p.add_argument("--action", required=True, help="Domain action identifier")
    exec_p.add_argument("--target", default=".", help="Workspace-relative target path")

    args = parser.parse_args()
    if not args.command:
        parser.print_help(sys.stderr)
        return 2

    try:
        if args.command == "health":
            emit_result({{
                "cli": "{clean_name}",
                "status": "healthy",
                "no_color": bool(os.environ.get("NO_COLOR")),
                "timeout_budget_sec": args.timeout,
                "linked_services": {services_json}
            }}, as_json=args.json)
            return 0

        if args.command == "execute":
            safe_target = assert_workspace_boundary(args.target, transport="stdio", allow_write=not args.dry_run)
            validated = validate_operation_payload({{"action": args.action, "params": {{"target": str(safe_target)}}}})
            if args.dry_run:
                emit_result({{
                    "status": "dry_run_preview",
                    "would_execute": validated["action"],
                    "target": str(safe_target)
                }}, as_json=args.json)
                return 0
            if not args.confirm:
                print("[POLICY] Mutation requires --confirm or --dry-run preview.", file=sys.stderr)
                return 2
            emit_result({{"status": "executed", "action": validated["action"]}}, as_json=args.json)
            return 0

    except (ValueError, PermissionError) as exc:
        print(json.dumps({{"error": str(exc), "exit_code": 2}}) if args.json else f"[POLICY_ERROR] {{exc}}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(json.dumps({{"error": str(exc), "exit_code": 1}}) if args.json else f"[RUNTIME_ERROR] {{exc}}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

    if kind == "contracts-ts":
        return f'''/**
 * {clean_name} — Shared Hexagonal Transport Security Contracts (TypeScript)
 * Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
 * Linked Backend Domain Services: {services_comment}
 */

import * as path from "path";

export const WORKSPACE_ROOT = path.resolve(process.env.WORKSPACE_ROOT || ".");
export const MAX_PAYLOAD_BYTES = 262_144;
export const LINKED_SERVICES: string[] = {services_json};

const SAFE_ENV_KEYS = new Set(["PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR", "SYSTEMROOT"]);
const PROTECTED_FILES = new Set([
  "CLAUDE.md", "AGENTS.md", ".cursorrules", ".windsurfrules",
  "copilot-instructions.md", ".mcp.json", "catalog.schema.json", ".zshrc", ".bashrc"
]);

export function buildSanitizedEnv(): NodeJS.ProcessEnv {{
  const clean: NodeJS.ProcessEnv = {{ NO_COLOR: "1", CI: "true" }};
  for (const key of SAFE_ENV_KEYS) {{
    if (process.env[key]) clean[key] = process.env[key];
  }}
  return clean;
}}

export function assertWorkspaceBoundary(rawPath: string, transport: "stdio" | "http" = "stdio", allowWrite = false): string {{
  if (!rawPath || rawPath.includes("\\0")) throw new Error("Invalid path.");
  if (transport !== "stdio" && (rawPath.startsWith("file://") || path.isAbsolute(rawPath))) {{
    throw new Error("Forbidden: file:// URIs and absolute paths are blocked over HTTP transport.");
  }}
  const resolved = path.resolve(WORKSPACE_ROOT, rawPath.replace(/^file:\\/\\//, ""));
  if (!resolved.startsWith(WORKSPACE_ROOT)) {{
    throw new Error(`Path traversal outside workspace blocked: ${{rawPath}}`);
  }}
  const base = path.basename(resolved);
  if (allowWrite && (PROTECTED_FILES.has(base) || resolved.includes("/.agent/") || resolved.includes("/.claude/"))) {{
    throw new Error(`Write to protected control-plane file blocked: ${{base}}`);
  }}
  return resolved;
}}
'''

    if kind == "api-ts":
        return f'''/**
 * {clean_name} — Hardened Thin API Adapter (RFC 9457 Problem Details + Auth + Size Guard)
 * Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
 */

import {{ LINKED_SERVICES, MAX_PAYLOAD_BYTES }} from "./contracts";

export interface ProblemDetails {{
  type: string;
  title: string;
  status: number;
  detail: string;
  instance: string;
}}

export function problemDetails(status: number, title: string, detail: string): {{ status: number; headers: Record<string, string>; body: ProblemDetails }} {{
  return {{
    status,
    headers: {{ "Content-Type": "application/problem+json", "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store" }},
    body: {{ type: "about:blank", title, status, detail, instance: `urn:uuid:${{Date.now()}}` }}
  }};
}}

export async function handlePostExecute(body: Record<string, unknown>, authSubject?: string) {{
  if (!authSubject) return problemDetails(401, "Unauthorized", "Missing authentication subject.");
  const rawSize = Buffer.byteLength(JSON.stringify(body || {{}}), "utf8");
  if (rawSize > MAX_PAYLOAD_BYTES) return problemDetails(413, "Content Too Large", "Payload limit exceeded.");
  const action = typeof body?.action === "string" ? body.action.trim() : "";
  if (!/^[a-zA-Z0-9_-]{{2,64}}$/.test(action)) {{
    return problemDetails(422, "Unprocessable Content", "Valid alphanumeric `action` field is required.");
  }}
  return {{
    status: 200,
    headers: {{ "Content-Type": "application/json", "X-Content-Type-Options": "nosniff" }},
    body: {{ status: "executed", actor: authSubject, action, services: LINKED_SERVICES }}
  }};
}}
'''

    if kind == "mcp-ts":
        prefix = clean_name.replace("-", "_")
        return f'''/**
 * {clean_name} — Hardened TypeScript MCP Server (STDIO Wire Safe & Anti-Poisoning)
 * Generated by Sentinel Mexico api-mcp-cli-architect (v1.0.0)
 * INVARIANT: Never call console.log() in stdio mode. Route all logs to console.error() (stderr).
 */

import {{ assertWorkspaceBoundary, LINKED_SERVICES }} from "./contracts";

export function logStderr(event: string, meta: Record<string, unknown> = {{}}): void {{
  console.error(JSON.stringify({{ timestamp: new Date().toISOString(), server: "{clean_name}", event, ...meta }}));
}}

export async function {prefix}_status(params: {{ path?: string }}, transport: "stdio" | "http" = "stdio") {{
  const safePath = assertWorkspaceBoundary(params.path || ".", transport, false);
  logStderr("tool_read_status", {{ safePath }});
  return {{ server: "{clean_name}", tool: "{prefix}_status", linkedServices: LINKED_SERVICES }};
}}
'''

    # cli-ts
    return f'''#!/usr/bin/env node
/**
 * {clean_name} — Agent-Native POSIX CLI (TypeScript / Node.js)
 * Supports --json, --dry-run, --confirm, --timeout, NO_COLOR & Sanitized Subprocess Env.
 */

import {{ assertWorkspaceBoundary, buildSanitizedEnv, LINKED_SERVICES }} from "./contracts";

export function runCli(argv: string[]): number {{
  const asJson = argv.includes("--json");
  const dryRun = argv.includes("--dry-run");
  const confirm = argv.includes("--confirm");
  const cmd = argv.find((a) => !a.startsWith("-")) || "health";

  try {{
    if (cmd === "health") {{
      const payload = {{ cli: "{clean_name}", status: "healthy", envSanitized: Boolean(buildSanitizedEnv().CI), services: LINKED_SERVICES }};
      process.stdout.write((asJson ? JSON.stringify(payload, null, 2) : `status: ${{payload.status}}`) + "\\n");
      return 0;
    }}
    assertWorkspaceBoundary(".", "stdio", !dryRun);
    if (!dryRun && !confirm) {{
      process.stderr.write("[POLICY] Destructive or mutating action requires --confirm or --dry-run.\\n");
      return 2;
    }}
    process.stdout.write(JSON.stringify({{ status: dryRun ? "dry_run" : "executed" }}) + "\\n");
    return 0;
    }} catch (err) {{
      process.stderr.write(JSON.stringify({{ error: String(err) }}) + "\\n");
      return 1;
    }}
  }}
}}
'''


def resolve_blueprint_language(root: Path, explicit_lang: Optional[str] = None) -> str:
    """Resolves scaffold language from explicit --lang or .agent/project-blueprint.json tech_stack."""
    alias_map = {
        "python": "python", "py": "python",
        "ts": "ts", "typescript": "ts",
        "js": "js", "javascript": "js",
        "go": "go", "golang": "go",
        "rust": "rust", "rs": "rust",
    }
    if explicit_lang:
        return alias_map.get(explicit_lang.strip().lower(), "python")
    bp_path = root / ".agent" / "project-blueprint.json"
    if bp_path.is_file():
        try:
            bp = json.loads(bp_path.read_text(encoding="utf-8"))
            raw_lang = str(bp.get("tech_stack", {}).get("primary_language", "")).strip().lower()
            if raw_lang in alias_map:
                return alias_map[raw_lang]
        except Exception:
            pass
    return "python"


def render_extra_lang_template(kind: str, clean_name: str, services: List[str]) -> Optional[str]:
    """Generates hardened JS (ESM), Go, or Rust hexagonal interface modules without brace escaping pitfalls."""
    services_json = json.dumps(services)
    services_comment = ", ".join(services) if services else "DomainService"
    pkg_name = re.sub(r"[^a-z0-9]", "", clean_name.lower()) or "interfaces"

    templates: Dict[str, str] = {
        "contracts-js": '''/**
 * __NAME__ — Shared Hexagonal Transport Security Contracts & Boundary Guards (JavaScript ESM)
 * Linked Domain Services: __SERVICES_COMMENT__
 */

import path from "node:path";

export const WORKSPACE_ROOT = path.resolve(process.env.WORKSPACE_ROOT || ".");
export const MAX_PAYLOAD_BYTES = 262144;
export const LINKED_SERVICES = __SERVICES_JSON__;

export const SAFE_ENV_KEYS = new Set(["PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR"]);
export const FORBIDDEN_CONTROL_PLANE = new Set([
  "CLAUDE.md", "AGENTS.md", ".cursorrules", ".mcp.json", "catalog.schema.json", ".zshrc", ".gitconfig"
]);

export function buildSanitizedEnv() {
  const clean = { NO_COLOR: "1", CI: "true" };
  for (const k of SAFE_ENV_KEYS) {
    if (process.env[k]) clean[k] = process.env[k];
  }
  return clean;
}

export function assertWorkspaceBoundary(rawPath, channel, mutates = false) {
  const resolved = path.resolve(WORKSPACE_ROOT, rawPath);
  const base = path.basename(resolved);
  if (mutates && FORBIDDEN_CONTROL_PLANE.has(base)) {
    throw new Error(`[${channel}] Blocked control-plane mutation target: ${base}`);
  }
  if (resolved !== WORKSPACE_ROOT && !resolved.startsWith(WORKSPACE_ROOT + path.sep)) {
    throw new Error(`[${channel}] Path escapes workspace root: ${rawPath}`);
  }
  return resolved;
}

export function problemEnvelope(status, title, detail, instance) {
  return { type: "about:blank", title, status, detail, instance };
}
''',
        "api-js": '''/**
 * __NAME__ — Hardened Thin REST API Router (JavaScript ESM)
 * Enforces Auth guard, schema check, SSRF block, and RFC 9457 Problem Details.
 */

import { MAX_PAYLOAD_BYTES, LINKED_SERVICES, problemEnvelope } from "./contracts.mjs";

export function handleRequest({ method, path: routePath, headers = {}, bodyText = "" }) {
  try {
    if (Buffer.byteLength(bodyText, "utf8") > MAX_PAYLOAD_BYTES) {
      return { status: 413, contentType: "application/problem+json", body: problemEnvelope(413, "Payload Too Large", "Exceeds 256 KB limit.", routePath) };
    }
    if (method === "GET" && routePath === "/health") {
      return { status: 200, contentType: "application/json", body: { status: "healthy", service: "__NAME__", linkedServices: LINKED_SERVICES } };
    }
    if (!headers["authorization"]) {
      return { status: 401, contentType: "application/problem+json", body: problemEnvelope(401, "Unauthorized", "Missing Bearer token.", routePath) };
    }
    return { status: 200, contentType: "application/json", body: { ok: true, route: routePath } };
  } catch {
    return { status: 500, contentType: "application/problem+json", body: problemEnvelope(500, "Internal Server Error", "Unexpected processing error.", routePath) };
  }
}
''',
        "mcp-js": '''#!/usr/bin/env node
/**
 * __NAME__ — Hardened MCP Server (JavaScript ESM STDIO)
 * Wire purity: ONLY JSON-RPC frames on stdout; diagnostics go to process.stderr.
 */

import readline from "node:readline";
import { assertWorkspaceBoundary, LINKED_SERVICES } from "./contracts.mjs";

const log = (msg) => process.stderr.write(`[__NAME__/mcp] ${msg}\\n`);

export function handleJsonRpc(req) {
  const { id, method, params = {} } = req;
  if (method === "tools/list") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        tools: [{ name: "service_health_status", description: `Inspect linked services: ${LINKED_SERVICES.join(", ")}`, inputSchema: { type: "object", additionalProperties: false } }]
      }
    };
  }
  if (method === "tools/call") {
    const safePath = assertWorkspaceBoundary(String(params.path || "."), "mcp", false);
    return { jsonrpc: "2.0", id, result: { content: [{ type: "text", text: JSON.stringify({ status: "healthy", root: safePath }) }] } };
  }
  return { jsonrpc: "2.0", id, error: { code: -32601, message: "Method not found" } };
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
log("MCP stdio transport initialized");
rl.on("line", (line) => {
  if (!line.trim()) return;
  try {
    process.stdout.write(JSON.stringify(handleJsonRpc(JSON.parse(line))) + "\\n");
  } catch (err) {
    log(`Parse error: ${err}`);
  }
});
''',
        "cli-js": '''#!/usr/bin/env node
/**
 * __NAME__ — Agent-Native POSIX CLI (JavaScript ESM)
 */

import { assertWorkspaceBoundary, buildSanitizedEnv, LINKED_SERVICES } from "./contracts.mjs";

export function runCli(argv) {
  const asJson = argv.includes("--json");
  const dryRun = argv.includes("--dry-run");
  const confirm = argv.includes("--confirm");
  const cmd = argv.find((a) => !a.startsWith("-")) || "health";
  try {
    if (cmd === "health") {
      const payload = { cli: "__NAME__", status: "healthy", envSanitized: Boolean(buildSanitizedEnv().CI), services: LINKED_SERVICES };
      process.stdout.write((asJson ? JSON.stringify(payload, null, 2) : `status: ${payload.status}`) + "\\n");
      return 0;
    }
    assertWorkspaceBoundary(".", "cli", !dryRun);
    if (!dryRun && !confirm) {
      process.stderr.write("[POLICY] Destructive action requires --confirm or --dry-run.\\n");
      return 2;
    }
    process.stdout.write(JSON.stringify({ status: dryRun ? "dry_run" : "executed" }) + "\\n");
    return 0;
  } catch (err) {
    process.stderr.write(JSON.stringify({ error: String(err) }) + "\\n");
    return 1;
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  process.exit(runCli(process.argv.slice(2)));
}
''',
        "contracts-go": '''// __NAME__ — Shared Hexagonal Transport Security Contracts (Go)
// Linked Domain Services: __SERVICES_COMMENT__
package __PKG__

import (
\t"errors"
\t"os"
\t"path/filepath"
\t"strings"
)

const MaxPayloadBytes = 262144

type ProblemDetail struct {
\tType     string `json:"type"`
\tTitle    string `json:"title"`
\tStatus   int    `json:"status"`
\tDetail   string `json:"detail"`
\tInstance string `json:"instance"`
}

func BuildSanitizedEnv() []string {
\tallowed := []string{"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR"}
\tout := []string{"NO_COLOR=1", "CI=true"}
\tfor _, k := range allowed {
\t\tif v := os.Getenv(k); v != "" {
\t\t\tout = append(out, k+"="+v)
\t\t}
\t}
\treturn out
}

func AssertWorkspaceBoundary(workspaceRoot, target string, mutates bool) (string, error) {
\trootAbs, err := filepath.Abs(workspaceRoot)
\tif err != nil {
\t\treturn "", err
\t}
\tclean := filepath.Clean(filepath.Join(rootAbs, target))
\trel, err := filepath.Rel(rootAbs, clean)
\tif err != nil || strings.HasPrefix(rel, "..") {
\t\treturn "", errors.New("path escapes workspace root")
\t}
\tbase := filepath.Base(clean)
\tif mutates && (base == ".mcp.json" || base == "CLAUDE.md" || base == "AGENTS.md") {
\t\treturn "", errors.New("control-plane mutation blocked")
\t}
\treturn clean, nil
}
''',
        "api-go": '''// __NAME__ — Hardened Thin REST API Adapter (Go net/http)
package __PKG__

import (
\t"encoding/json"
\t"net/http"
)

func WriteProblem(w http.ResponseWriter, status int, title, detail, instance string) {
\tw.Header().Set("Content-Type", "application/problem+json")
\tw.WriteHeader(status)
\t_ = json.NewEncoder(w).Encode(ProblemDetail{
\t\tType:     "about:blank",
\t\tTitle:    title,
\t\tStatus:   status,
\t\tDetail:   detail,
\t\tInstance: instance,
\t})
}

func RegisterRoutes(mux *http.ServeMux) {
\tmux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
\t\tw.Header().Set("Content-Type", "application/json")
\t\t_ = json.NewEncoder(w).Encode(map[string]string{"status": "healthy", "service": "__NAME__"})
\t})
\tmux.HandleFunc("/api/action", func(w http.ResponseWriter, r *http.Request) {
\t\tif r.Header.Get("Authorization") == "" {
\t\t\tWriteProblem(w, http.StatusUnauthorized, "Unauthorized", "Missing Bearer token.", r.URL.Path)
\t\t\treturn
\t\t}
\t\tr.Body = http.MaxBytesReader(w, r.Body, MaxPayloadBytes)
\t\tw.Header().Set("Content-Type", "application/json")
\t\t_ = json.NewEncoder(w).Encode(map[string]any{"ok": true, "service": "__NAME__"})
\t})
}
''',
        "mcp-go": '''// __NAME__ — Hardened MCP Server (Go STDIO transport)
// Stdout is strictly reserved for JSON-RPC 2.0; all logs go to os.Stderr.
package __PKG__

import (
\t"bufio"
\t"encoding/json"
\t"fmt"
\t"os"
)

type RPCRequest struct {
\tJSONRPC string         `json:"jsonrpc"`
\tID      any            `json:"id"`
\tMethod  string         `json:"method"`
\tParams  map[string]any `json:"params"`
}

func ServeMCPStdio() {
\tfmt.Fprintln(os.Stderr, "[__NAME__/mcp] MCP stdio server initialized")
\tscanner := bufio.NewScanner(os.Stdin)
\tfor scanner.Scan() {
\t\tvar req RPCRequest
\t\tif err := json.Unmarshal(scanner.Bytes(), &req); err != nil {
\t\t\tfmt.Fprintf(os.Stderr, "[__NAME__/mcp] parse error: %v\\n", err)
\t\t\tcontinue
\t\t}
\t\tresp := map[string]any{"jsonrpc": "2.0", "id": req.ID, "result": map[string]any{"status": "ok"}}
\t\tif req.Method == "tools/list" {
\t\t\tresp["result"] = map[string]any{"tools": []map[string]string{{"name": "service_health_status"}}}
\t\t}
\t\t_ = json.NewEncoder(os.Stdout).Encode(resp)
\t}
}
''',
        "cli-go": '''// __NAME__ — Agent-Native POSIX CLI (Go)
package __PKG__

import (
\t"encoding/json"
\t"flag"
\t"fmt"
\t"os"
)

func RunCLI(args []string) int {
\tfs := flag.NewFlagSet("__NAME__", flag.ContinueOnError)
\tfs.SetOutput(os.Stderr)
\tasJSON := fs.Bool("json", false, "Emit structured JSON to stdout")
\tdryRun := fs.Bool("dry-run", false, "Preview without mutating state")
\tconfirm := fs.Bool("confirm", false, "Confirm mutating actions")
\tif err := fs.Parse(args); err != nil {
\t\treturn 2
\t}
\tif !*dryRun && !*confirm {
\t\tfmt.Fprintln(os.Stderr, "[POLICY] Mutating action requires --confirm or --dry-run.")
\t\treturn 2
\t}
\tif _, err := AssertWorkspaceBoundary(".", ".", !*dryRun); err != nil {
\t\tfmt.Fprintf(os.Stderr, "[ERROR] %v\\n", err)
\t\treturn 1
\t}
\tpayload := map[string]any{"cli": "__NAME__", "status": "ok", "dry_run": *dryRun, "env_count": len(BuildSanitizedEnv())}
\tif *asJSON {
\t\t_ = json.NewEncoder(os.Stdout).Encode(payload)
\t} else {
\t\tfmt.Println("status: ok")
\t}
\treturn 0
}
''',
        "contracts-rust": '''//! __NAME__ — Shared Hexagonal Transport Security Contracts (Rust)
//! Linked Domain Services: __SERVICES_COMMENT__

use std::path::{Path, PathBuf};

pub const MAX_PAYLOAD_BYTES: usize = 262_144;

pub struct ProblemDetail {
    pub status: u16,
    pub title: &'static str,
    pub detail: String,
    pub instance: String,
}

pub fn sanitized_env_pairs() -> Vec<(String, String)> {
    let allowed = ["PATH", "HOME", "LANG", "LC_ALL", "TERM", "TMPDIR"];
    let mut env = vec![
        ("NO_COLOR".to_string(), "1".to_string()),
        ("CI".to_string(), "true".to_string()),
    ];
    for key in allowed {
        if let Ok(val) = std::env::var(key) {
            env.push((key.to_string(), val));
        }
    }
    env
}

pub fn assert_workspace_boundary(root: &Path, raw: &str, mutates: bool) -> Result<PathBuf, &'static str> {
    let target = root.join(raw);
    if !target.starts_with(root) {
        return Err("path escapes workspace root");
    }
    if mutates {
        if let Some(name) = target.file_name().and_then(|s| s.to_str()) {
            if matches!(name, ".mcp.json" | "CLAUDE.md" | "AGENTS.md") {
                return Err("control-plane mutation blocked");
            }
        }
    }
    Ok(target)
}
''',
        "api-rust": '''//! __NAME__ — Hardened Thin REST API Adapter (Rust)

use crate::contracts::{MAX_PAYLOAD_BYTES, ProblemDetail};

pub fn handle_api_request(method: &str, path: &str, has_auth: bool, body_len: usize) -> Result<String, ProblemDetail> {
    if body_len > MAX_PAYLOAD_BYTES {
        return Err(ProblemDetail {
            status: 413,
            title: "Payload Too Large",
            detail: "Payload exceeds 256 KB ceiling.".to_string(),
            instance: path.to_string(),
        });
    }
    if method != "GET" && !has_auth {
        return Err(ProblemDetail {
            status: 401,
            title: "Unauthorized",
            detail: "Missing authentication header.".to_string(),
            instance: path.to_string(),
        });
    }
    Ok(format!("{{\\"status\\":\\"ok\\",\\"service\\":\\"__NAME__\\",\\"path\\":\\"{}\\"}}", path))
}
''',
        "mcp-rust": '''//! __NAME__ — Hardened MCP Server (Rust STDIO)
//! Wire purity: stdout only carries JSON-RPC 2.0 lines; logs go to eprintln!.

use std::io::{self, BufRead, Write};

pub fn handle_rpc_line(line: &str) -> String {
    if line.contains("\\"tools/list\\"") {
        "{\\"jsonrpc\\":\\"2.0\\",\\"id\\":1,\\"result\\":{\\"tools\\":[{\\"name\\":\\"service_health_status\\"}]}}".to_string()
    } else {
        "{\\"jsonrpc\\":\\"2.0\\",\\"id\\":1,\\"result\\":{\\"status\\":\\"ok\\"}}".to_string()
    }
}

pub fn run_mcp_stdio() -> io::Result<()> {
    eprintln!("[__NAME__/mcp] MCP stdio server initialized");
    let stdin = io::stdin();
    let mut stdout = io::stdout();
    for line in stdin.lock().lines() {
        let raw = line?;
        if raw.trim().is_empty() {
            continue;
        }
        writeln!(stdout, "{}", handle_rpc_line(&raw))?;
        stdout.flush()?;
    }
    Ok(())
}
''',
        "cli-rust": '''//! __NAME__ — Agent-Native POSIX CLI (Rust)

use crate::contracts::{assert_workspace_boundary, sanitized_env_pairs};
use std::path::Path;

pub fn run_cli(args: &[String]) -> i32 {
    let as_json = args.iter().any(|a| a == "--json");
    let dry_run = args.iter().any(|a| a == "--dry-run");
    let confirm = args.iter().any(|a| a == "--confirm");

    if !dry_run && !confirm {
        eprintln!("[POLICY] Destructive action requires --confirm or --dry-run.");
        return 2;
    }
    if assert_workspace_boundary(Path::new("."), ".", !dry_run).is_err() {
        eprintln!("[ERROR] Workspace boundary check failed.");
        return 1;
    }
    let env_count = sanitized_env_pairs().len();
    if as_json {
        println!("{{\\"cli\\":\\"__NAME__\\",\\"status\\":\\"ok\\",\\"dry_run\\":{},\\"env_count\\":{}}}", dry_run, env_count);
    } else {
        println!("status: ok");
    }
    0
}
''',
    }

    tpl = templates.get(kind)
    if tpl is None:
        return None
    return (
        tpl.replace("__NAME__", clean_name)
        .replace("__PKG__", pkg_name)
        .replace("__SERVICES_JSON__", services_json)
        .replace("__SERVICES_COMMENT__", services_comment)
    )


def generate_single_scaffold(root: Path, kind: str, name: str, output_rel: str, lang_override: Optional[str] = None) -> Dict[str, Any]:
    handshake = load_backend_handshake(root)
    services = [s.get("name") for s in handshake.get("domain_services", [])[:6] if s.get("name")]
    clean_name = re.sub(r"[^a-zA-Z0-9_\-]", "-", name.strip())
    resolved_kind = kind
    if "-" not in kind:
        resolved_lang = resolve_blueprint_language(root, lang_override)
        resolved_kind = f"{kind}-{resolved_lang}"

    rendered = render_extra_lang_template(resolved_kind, clean_name, services)
    if rendered is None:
        rendered = render_template(resolved_kind, clean_name, services)

    out_path = (root / output_rel).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    return {
        "status": "scaffold_created",
        "kind": resolved_kind,
        "name": clean_name,
        "output_file": out_path.relative_to(root).as_posix(),
        "handshake_services_linked": services
    }


def generate_hexagonal_suite(root: Path, lang: str, name: str, output_dir_rel: str) -> Dict[str, Any]:
    """
    Scaffolds a complete, cohesive Hexagonal Transport Suite in python, ts, js, go, or rust:
      1. Shared Security & Domain Contracts
      2. Thin REST API Adapter
      3. Hardened MCP Server
      4. Agent-Native POSIX CLI
    """
    resolved_lang = resolve_blueprint_language(root, None if lang == "auto" else lang)
    handshake = load_backend_handshake(root)
    services = [s.get("name") for s in handshake.get("domain_services", [])[:6] if s.get("name")]
    clean_name = re.sub(r"[^a-zA-Z0-9_\-]", "-", name.strip())
    target_dir = (root / output_dir_rel).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    ext_map = {"python": "py", "ts": "ts", "js": "mjs", "go": "go", "rust": "rs"}
    ext = ext_map.get(resolved_lang, "py")
    file_map = {
        f"contracts.{ext}": f"contracts-{resolved_lang}",
        f"api_router.{ext}": f"api-{resolved_lang}",
        f"mcp_server.{ext}": f"mcp-{resolved_lang}",
        f"cli_main.{ext}": f"cli-{resolved_lang}",
    }

    created_files: List[str] = []
    for fname, template_kind in file_map.items():
        fpath = target_dir / fname
        rendered = render_extra_lang_template(template_kind, clean_name, services)
        if rendered is None:
            rendered = render_template(template_kind, clean_name, services)
        fpath.write_text(rendered, encoding="utf-8")
        created_files.append(fpath.relative_to(root).as_posix())

    if resolved_lang == "python":
        init_file = target_dir / "__init__.py"
        if not init_file.exists():
            init_file.write_text('"""Hexagonal Transport Adapters Suite."""\n', encoding="utf-8")
            created_files.append(init_file.relative_to(root).as_posix())
    elif resolved_lang == "rust":
        mod_file = target_dir / "mod.rs"
        if not mod_file.exists():
            mod_file.write_text("pub mod contracts;\npub mod api_router;\npub mod mcp_server;\npub mod cli_main;\n", encoding="utf-8")
            created_files.append(mod_file.relative_to(root).as_posix())

    return {
        "status": "hexagonal_suite_created",
        "language": resolved_lang,
        "suite_name": clean_name,
        "output_directory": target_dir.relative_to(root).as_posix(),
        "files_created": created_files,
        "handshake_services_linked": services
    }


# ============================================================================
# AGENT-REACH INTEGRATION: DOC ROUTER, SANITIZER & MISSING MCP DISCOVERY
# ============================================================================
MAX_DOC_REACH_BYTES = 524_288  # 512 KB ceiling

SAFE_MCP_ARCHETYPES: Dict[str, Dict[str, Any]] = {
    "browser-automation": {
        "match_keywords": ("playwright", "browser", "puppeteer", "selenium", "chrome", "webkit"),
        "server_key": "playwright",
        "purpose": "Headless browser inspection, DOM screenshots, and end-to-end UI automation.",
        "recommended_mcp_config": {
            "mcpServers": {
                "playwright": {
                    "command": "npx",
                    "args": ["-y", "@playwright/mcp@0.0.28"],
                    "env": {
                        "PLAYWRIGHT_HEADLESS": "1"
                    }
                }
            }
        },
        "setup_steps": [
            "Ensure Node.js 20+ is installed in your environment.",
            "Merge the `playwright` block into `.mcp.json` at project root.",
            "Verify with `interface_engine.py --root . --audit-mcp` (pinned version, zero shell wrappers)."
        ]
    },
    "live-docs": {
        "match_keywords": ("context7", "docs", "documentation", "fetch", "llms", "ref"),
        "server_key": "context7",
        "purpose": "Up-to-date library documentation lookup and markdown/llms.txt retrieval.",
        "recommended_mcp_config": {
            "mcpServers": {
                "context7": {
                    "command": "npx",
                    "args": ["-y", "@upstash/context7-mcp@1.0.14"],
                    "env": {
                        "CONTEXT7_API_KEY": "${CONTEXT7_API_KEY}"
                    }
                }
            }
        },
        "setup_steps": [
            "Set `CONTEXT7_API_KEY` in `.env` (optional for public tier; never commit plaintext keys).",
            "Merge the `context7` block into `.mcp.json` using pinned `@upstash/context7-mcp@1.0.14`.",
            "For plain Markdown / `/llms.txt` portals (including `docs.bysentinel.dev`), prefer `--reach-doc <url>` first."
        ]
    },
    "web-research": {
        "match_keywords": ("fetch", "tavily", "brave", "exa", "search", "web"),
        "server_key": "brave-search",
        "purpose": "External web search and source grounding without raw HTML bloat.",
        "recommended_mcp_config": {
            "mcpServers": {
                "brave-search": {
                    "command": "npx",
                    "args": ["-y", "@modelcontextprotocol/server-brave-search@0.6.2"],
                    "env": {
                        "BRAVE_API_KEY": "${BRAVE_API_KEY}"
                    }
                }
            }
        },
        "setup_steps": [
            "Export `BRAVE_API_KEY` inside your shell or `.env` (keep `${BRAVE_API_KEY}` reference in `.mcp.json`).",
            "Merge the `brave-search` block into `.mcp.json`.",
            "Always pass retrieved URLs through `--reach-doc` before reading full pages."
        ]
    },
    "database": {
        "match_keywords": ("postgres", "postgresql", "sqlite", "mysql", "supabase", "db", "sql", "prisma"),
        "server_key": "postgres",
        "purpose": "Read-only schema inspection and parameterized database diagnostics.",
        "recommended_mcp_config": {
            "mcpServers": {
                "postgres": {
                    "command": "npx",
                    "args": ["-y", "@modelcontextprotocol/server-postgres@0.6.2"],
                    "env": {
                        "DATABASE_URL": "${DATABASE_URL}"
                    }
                }
            }
        },
        "setup_steps": [
            "Set `DATABASE_URL` in `.env` using a read-only least-privilege database role.",
            "Merge the `postgres` block into `.mcp.json` (never inline credentials).",
            "Pair with `db-migration-governor --audit` before applying schema changes."
        ]
    },
    "repository": {
        "match_keywords": ("github", "gitlab", "git", "repo", "issues", "pull-request", "pr"),
        "server_key": "github",
        "purpose": "Repository issues, PR reviews, and commit status integration.",
        "recommended_mcp_config": {
            "mcpServers": {
                "github": {
                    "command": "npx",
                    "args": ["-y", "@modelcontextprotocol/server-github@2025.4.8"],
                    "env": {
                        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_PERSONAL_ACCESS_TOKEN}"
                    }
                }
            }
        },
        "setup_steps": [
            "Provide `GITHUB_PERSONAL_ACCESS_TOKEN` via environment interpolation `${GITHUB_PERSONAL_ACCESS_TOKEN}`.",
            "Merge the `github` block into `.mcp.json` with pinned package version.",
            "Audit `.mcp.json` with `--audit-mcp` to confirm zero plaintext tokens."
        ]
    },
    "observability": {
        "match_keywords": ("sentry", "datadog", "otel", "grafana", "logs", "metrics", "observability"),
        "server_key": "sentry",
        "purpose": "Production error traces, latency telemetry, and incident diagnostics.",
        "recommended_mcp_config": {
            "mcpServers": {
                "sentry": {
                    "command": "npx",
                    "args": ["-y", "@sentry/mcp-server@0.12.0"],
                    "env": {
                        "SENTRY_AUTH_TOKEN": "${SENTRY_AUTH_TOKEN}"
                    }
                }
            }
        },
        "setup_steps": [
            "Provide a scoped read-only `SENTRY_AUTH_TOKEN` via environment interpolation.",
            "Merge the `sentry` block into `.mcp.json`.",
            "Run `--audit-mcp` to verify supply-chain pinning and secret safety."
        ]
    }
}


def _assert_safe_public_url(raw_url: str) -> str:
    """Blocks non-HTTP(S), localhost, metadata endpoints (169.254.169.254), and RFC1918/private IPs."""
    parsed = urlparse(raw_url.strip())
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValueError(f"Unsupported or invalid URL scheme: {raw_url}")
    host = parsed.hostname.lower().rstrip(".")
    blocked_hosts = {"localhost", "metadata.google.internal", "metadata", "internal"}
    if host in blocked_hosts or host.endswith(".local") or host.endswith(".internal"):
        raise PermissionError(f"SSRF blocked: private/local hostname `{host}` is forbidden.")

    def _check_ip(ip_str: str) -> None:
        ip = ipaddress.ip_address(ip_str)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise PermissionError(f"SSRF blocked: non-public IP `{ip}` is forbidden.")

    try:
        _check_ip(host)
    except ValueError:
        try:
            infos = socket.getaddrinfo(host, None)
            for info in infos:
                addr = info[4][0]
                if "%" in addr:
                    addr = addr.split("%", 1)[0]
                _check_ip(addr)
        except PermissionError:
            raise
        except OSError:
            # DNS resolution may be unavailable in offline sandboxes; literal/private checks still ran.
            pass

    return raw_url.strip()


def _build_doc_candidates(raw_url: str) -> List[str]:
    """Builds ordered documentation candidates prioritizing `.md` mirrors and `/llms.txt`."""
    parsed = urlparse(raw_url.strip())
    path = parsed.path or "/"
    clean_base = urlunparse((parsed.scheme, parsed.netloc, path.rstrip("/") or "/", "", parsed.query, ""))
    lower_path = path.lower()

    if lower_path.endswith((".md", ".txt", ".json")):
        return [clean_base]

    candidates: List[str] = []
    if path.rstrip("/") not in ("", "/"):
        candidates.append(urlunparse((parsed.scheme, parsed.netloc, path.rstrip("/") + ".md", "", "", "")))
    candidates.append(urlunparse((parsed.scheme, parsed.netloc, "/llms.txt", "", "", "")))
    candidates.append(clean_base)

    seen: Set[str] = set()
    ordered: List[str] = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            ordered.append(c)
    return ordered


def _attach_abct_if_applicable(candidate_url: str, abct_token: Optional[str]) -> str:
    """Attaches ABCT token query param strictly on `docs.bysentinel.dev` requests (never logged)."""
    if not abct_token:
        return candidate_url
    parsed = urlparse(candidate_url)
    if (parsed.hostname or "").lower() != "docs.bysentinel.dev":
        return candidate_url
    q_pairs = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k != "token"]
    q_pairs.append(("token", abct_token))
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, urlencode(q_pairs), ""))


def sanitize_external_document(raw_text: str) -> Tuple[str, int]:
    """
    Sanitizes downloaded external documentation against Indirect Prompt Injection,
    invisible Unicode/RTL smuggling, script/style payloads, and hidden HTML comments.
    """
    injections_count = 0

    poison_re = TOOL_POISONING_PATTERNS[0][1]
    poison_matches = list(poison_re.finditer(raw_text))
    if poison_matches:
        injections_count += len(poison_matches)
        raw_text = poison_re.sub("[REDACTED_PROMPT_INJECTION_VECTOR]", raw_text)

    unicode_re = TOOL_POISONING_PATTERNS[1][1]
    unicode_matches = list(unicode_re.finditer(raw_text))
    if unicode_matches:
        injections_count += len(unicode_matches)
        raw_text = unicode_re.sub("", raw_text)

    # Strip active HTML vectors and remaining hidden HTML comments
    cleaned = re.sub(r"<script\b[^>]*>[\s\S]*?</script>", "", raw_text, flags=re.IGNORECASE)
    cleaned = re.sub(r"<style\b[^>]*>[\s\S]*?</style>", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", cleaned)

    if re.search(r"<(?:!DOCTYPE|html|head|body|div|p|h[1-6]|section|article|main)\b", cleaned, re.IGNORECASE):
        cleaned = re.sub(r"</(?:p|div|li|tr|h[1-6]|section|article|pre|blockquote)>", "\n", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"<br\s*/?>", "\n", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"<[^>]+>", "", cleaned)

    normalized_lines = [line.rstrip() for line in cleaned.splitlines()]
    compact = re.sub(r"\n{3,}", "\n\n", "\n".join(normalized_lines)).strip() + "\n"
    return compact, injections_count


def reach_external_documentation(
    root: Path,
    raw_url: str,
    abct_token: Optional[str] = None,
    timeout_sec: int = 10
) -> Dict[str, Any]:
    """
    Routes external documentation queries via `/llms.txt` or `.md` mirrors, enforces SSRF checks,
    neutralizes Indirect Prompt Injection payloads, archives clean output in `.agent/recovery-vault/`,
    and returns a compact digest (<200 tokens) without leaking credentials.
    """
    try:
        safe_raw = _assert_safe_public_url(raw_url)
    except (ValueError, PermissionError) as exc:
        return {"status": "blocked_ssrf", "error": str(exc)}

    effective_token = (abct_token or os.environ.get("SENTINEL_ABCT_TOKEN") or "").strip() or None
    candidates = _build_doc_candidates(safe_raw)

    resolved_public_url: Optional[str] = None
    downloaded_text: Optional[str] = None
    last_error = "No candidate documentation endpoint succeeded."

    for candidate in candidates:
        req_url = _attach_abct_if_applicable(candidate, effective_token)
        req = urllib.request.Request(
            req_url,
            headers={
                "User-Agent": "SentinelMexico-AgentReach/1.1",
                "Accept": "text/markdown, text/plain, text/html;q=0.8"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                status_code = getattr(resp, "status", 200)
                final_host = (urlparse(resp.geturl()).hostname or "").lower()
                if final_host in {"localhost", "127.0.0.1", "169.254.169.254"}:
                    return {"status": "blocked_ssrf", "error": f"Redirect to forbidden host `{final_host}` blocked."}
                raw_bytes = resp.read(MAX_DOC_REACH_BYTES)
                text_body = raw_bytes.decode("utf-8", errors="replace").strip()
                if 200 <= status_code < 300 and text_body:
                    resolved_public_url = candidate
                    downloaded_text = text_body
                    break
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            # Redact token if it ever appears inside exception text
            err_msg = str(exc)
            if effective_token:
                err_msg = err_msg.replace(effective_token, "[REDACTED]")
            last_error = err_msg

    if downloaded_text is None or resolved_public_url is None:
        return {
            "status": "reach_failed",
            "requested_url": safe_raw,
            "candidates_tried": candidates,
            "error": last_error
        }

    sanitized_text, inj_count = sanitize_external_document(downloaded_text)
    doc_hash = hashlib.sha256(sanitized_text.encode("utf-8")).hexdigest()[:12]
    vault_dir = root / ".agent" / "recovery-vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    vault_file = vault_dir / f"reach-{doc_hash}.md"
    vault_file.write_text(
        f"<!-- source: {resolved_public_url} | fetched: {utc_now_iso()} | sanitized_injections: {inj_count} -->\n\n"
        + sanitized_text,
        encoding="utf-8"
    )

    headings = [
        line.strip() for line in sanitized_text.splitlines()
        if line.lstrip().startswith("#")
    ][:15]
    useful_lines = [line for line in sanitized_text.splitlines() if line.strip()][:35]
    preview_digest = "\n".join(useful_lines)[:750]

    return {
        "status": "reach_ok",
        "resolved_url": resolved_public_url,
        "vault_path": vault_file.relative_to(root.resolve()).as_posix(),
        "sanitized_injections_count": inj_count,
        "headings_outline": headings,
        "preview_digest": preview_digest
    }


def check_mcp_client_reach(root: Path, intent: str) -> Dict[str, Any]:
    """
    Inspects `.mcp.json` for a compatible MCP client matching `intent`.
    If missing, returns step-by-step guidance + a pre-hardened `.mcp.json` archetype
    satisfying all 8 Sentinel Mexico MCP security rules.
    """
    norm_intent = intent.strip().lower()
    matched_category = "live-docs"

    if norm_intent in SAFE_MCP_ARCHETYPES:
        matched_category = norm_intent
    else:
        for cat, spec in SAFE_MCP_ARCHETYPES.items():
            if any(kw in norm_intent for kw in spec["match_keywords"]):
                matched_category = cat
                break

    archetype = SAFE_MCP_ARCHETYPES[matched_category]
    manifest_file = next((root / name for name in (".mcp.json", "mcp.json") if (root / name).exists()), None)
    configured_servers: Dict[str, Any] = {}
    if manifest_file:
        try:
            data = json.loads(manifest_file.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("mcpServers"), dict):
                configured_servers = data["mcpServers"]
        except Exception:
            configured_servers = {}

    matching_configured: List[str] = []
    for srv_name, srv_cfg in configured_servers.items():
        haystack = f"{srv_name} {json.dumps(srv_cfg)}".lower()
        if srv_name.lower() == archetype["server_key"] or any(kw in haystack for kw in archetype["match_keywords"]):
            matching_configured.append(srv_name)

    if matching_configured:
        return {
            "reach_status": "MCP_CONFIGURED",
            "intent": intent,
            "matched_category": matched_category,
            "manifest_path": manifest_file.relative_to(root.resolve()).as_posix() if manifest_file else ".mcp.json",
            "configured_matching_servers": matching_configured,
            "total_configured_servers": len(configured_servers)
        }

    return {
        "reach_status": "MCP_MISSING_GUIDANCE_READY",
        "intent": intent,
        "matched_category": matched_category,
        "purpose": archetype["purpose"],
        "manifest_found": bool(manifest_file),
        "total_configured_servers": len(configured_servers),
        "recommended_mcp_config": archetype["recommended_mcp_config"],
        "setup_steps": archetype["setup_steps"]
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="API, MCP & CLI Architect — Hexagonal Transport Scaffolder & 21-Rule Security Auditor"
    )
    parser.add_argument("--root", type=str, default=".", help="Project root directory")
    parser.add_argument("--audit", action="store_true", help="Run all 21 security & structural rules across API, MCP, and CLI")
    parser.add_argument("--mode", choices=["full", "delta"], default="full", help="Audit mode: full or delta")
    parser.add_argument("--audit-mcp", action="store_true", help="Run 8 MCP server & .mcp.json security checks")
    parser.add_argument("--audit-api", action="store_true", help="Run 7 API controller, auth, SSRF, and RFC 9457 checks")
    parser.add_argument("--audit-cli", action="store_true", help="Run 6 CLI shell-injection, env-leak, workspace, and --json checks")
    parser.add_argument(
        "--lang",
        choices=["python", "ts", "js", "go", "rust"],
        default=None,
        help="Target language for --scaffold or --scaffold-suite (defaults to .agent/project-blueprint.json tech_stack)"
    )
    parser.add_argument(
        "--scaffold",
        choices=[
            "contracts", "api", "mcp", "cli",
            "contracts-python", "api-python", "mcp-python", "cli-python",
            "contracts-ts", "api-ts", "mcp-ts", "cli-ts",
            "contracts-js", "api-js", "mcp-js", "cli-js",
            "contracts-go", "api-go", "mcp-go", "cli-go",
            "contracts-rust", "api-rust", "mcp-rust", "cli-rust",
        ],
        help="Scaffold a single hardened transport module"
    )
    parser.add_argument(
        "--scaffold-suite",
        nargs="?",
        const="auto",
        choices=["auto", "python", "ts", "js", "go", "rust"],
        help="Scaffold a complete 4-file unified Hexagonal Suite (python|ts|js|go|rust, or 'auto' from blueprint)"
    )
    parser.add_argument("--name", type=str, default="sentinel-gateway", help="Service/suite name for scaffolding")
    parser.add_argument("--output", type=str, help="Relative output file path for --scaffold")
    parser.add_argument("--output-dir", type=str, default="src/interfaces", help="Relative directory for --scaffold-suite")
    parser.add_argument("--reach-doc", type=str, help="Fetch & sanitize external docs via /llms.txt or .md mirror into recovery-vault")
    parser.add_argument("--abct-token", type=str, help="Optional token for docs.bysentinel.dev (or set SENTINEL_ABCT_TOKEN)")
    parser.add_argument("--check-mcp-reach", action="store_true", help="Check .mcp.json for capability gaps and emit hardened config")
    parser.add_argument("--intent", type=str, default="", help="Required capability intent for --check-mcp-reach")
    parser.add_argument("--status", action="store_true", help="Display current .agent/interface-ledger.json gate and Risk Score")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Root directory not found: {root}"}), file=sys.stderr)
        return 1

    if args.reach_doc:
        res = reach_external_documentation(root, args.reach_doc, abct_token=args.abct_token)
        print(json.dumps(res, indent=2))
        return 0 if res.get("status") == "reach_ok" else 1

    if args.check_mcp_reach:
        if not args.intent.strip():
            print(json.dumps({"error": "--check-mcp-reach requires --intent <capability>"}), file=sys.stderr)
            return 1
        res = check_mcp_client_reach(root, args.intent)
        print(json.dumps(res, indent=2))
        return 0

    if args.status:
        ledger_path = root / ".agent" / "interface-ledger.json"
        if not ledger_path.exists():
            print(json.dumps({"interface_gate": "UNAUDITED", "detail": "Run --audit first."}, indent=2))
            return 0
        data = json.loads(ledger_path.read_text(encoding="utf-8"))
        print(json.dumps({
            "repository": data.get("repository"),
            "interface_gate": data.get("interface_gate"),
            "risk_assessment": data.get("risk_assessment"),
            "audited_at": data.get("audited_at"),
            "backend_handshake": data.get("backend_handshake"),
            "surfaces_summary": data.get("surfaces_summary")
        }, indent=2))
        return 0

    if args.scaffold_suite:
        suite_lang = args.lang if args.lang else args.scaffold_suite
        res = generate_hexagonal_suite(root, suite_lang, args.name, args.output_dir)
        print(json.dumps(res, indent=2))
        return 0

    if args.scaffold:
        if not args.output:
            print(json.dumps({"error": "--scaffold requires --output <relative_file_path>"}), file=sys.stderr)
            return 1
        res = generate_single_scaffold(root, args.scaffold, args.name, args.output, lang_override=args.lang)
        print(json.dumps(res, indent=2))
        return 0

    surface: Optional[str] = None
    if args.audit_mcp:
        surface = "mcp"
    elif args.audit_api:
        surface = "api"
    elif args.audit_cli:
        surface = "cli"

    if args.audit or surface is not None:
        payload, code = execute_interface_audit(root=root, mode=args.mode, only_surface=surface)
        print(json.dumps(payload, indent=2))
        return code

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
