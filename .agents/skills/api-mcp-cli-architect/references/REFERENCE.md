# API, MCP & CLI Architect — Hexagonal Transport & 21-Rule Security Reference

## 1. Unified Hexagonal Transport Architecture (`--scaffold-suite`)

Instead of building disconnected endpoints, MCP tools, and CLI scripts that diverge in validation and security posture, `api-mcp-cli-architect` enforces a single **Hexagonal Inbound Layer**:

```text
                  +---------------------------------------------+
                  |         .agent/backend-ledger.json          |
                  |     (Domain Services, Data Models, .env)    |
                  +----------------------+----------------------+
                                         |
                  +----------------------v----------------------+
                  |      Shared Transport Contract Module       |
                  |         (contracts.py / contracts.ts)       |
                  |  • Workspace Confinement & Control Shield   |
                  |  • Payload Size & Schema Validation         |
                  |  • SSRF Private-IP/Metadata Filter          |
                  |  • Subprocess Env Allowlisting (env -i)     |
                  +----------------------+----------------------+
                                         |
         +-------------------------------+-------------------------------+
         |                               |                               |
         v                               v                               v
+-----------------+             +-----------------+             +-----------------+
|   API Adapter   |             |   MCP Adapter   |             |   CLI Adapter   |
|  api_router.*   |             |  mcp_server.*   |             |   cli_main.*    |
| • Auth & Rate   |             | • stdio stderr  |             | • --json stdout |
| • RFC 9457 JSON |             | • Anti-Poison   |             | • --dry-run     |
| • No-Wild CORS  |             | • No Shadowing  |             | • --timeout     |
+-----------------+             +-----------------+             +-----------------+
```

---

## 2. The 21 Deterministic Security & Structural Rules

### A. HTTP / REST API Medium (7 Rules)
1. `API_MUTATION_MISSING_AUTH_GUARD` (`CRITICAL`): Blocks `POST`/`PUT`/`DELETE`/`PATCH` routes lacking authentication middleware.
2. `API_SSRF_OR_METADATA_EGRESS` (`CRITICAL`): Blocks user-controlled URLs passed to outbound HTTP clients (protects `169.254.169.254` and RFC 1918 networks).
3. `API_UNVALIDATED_RAW_BODY` (`HIGH`): Blocks mutation handlers consuming raw `req.body` / `request.json` without schema validation.
4. `API_RAW_STACKTRACE_LEAK` (`HIGH`): Blocks returning `traceback.format_exc()` or `err.stack` in HTTP responses; mandates RFC 9457 `application/problem+json`.
5. `API_CORS_WILDCARD_WITH_CREDENTIALS` (`HIGH`): Blocks `Access-Control-Allow-Origin: *` paired with `allow_credentials=True`.
6. `API_FAT_CONTROLLER_DB_CALL` (`MEDIUM`): Flags direct SQL/ORM queries inside HTTP transport controllers.
7. `API_MISSING_RATE_OR_SIZE_LIMIT` (`MEDIUM`): Flags mutating controllers lacking rate limiting or `MAX_PAYLOAD_BYTES` guards.

### B. Model Context Protocol (MCP) Medium (8 Rules)
1. `MCP_STDIO_STDOUT_CORRUPTION` (`CRITICAL`): Blocks `print()` (to stdout) or `console.log()` that corrupt JSON-RPC 2.0 `stdio` frames.
2. `MCP_TOOL_DESCRIPTION_POISONING` (`CRITICAL`): Blocks prompt injection, hidden HTML comments, and base64 payloads in tool descriptions (`AutoMalTool` / `TP1` / `TP3`).
3. `MCP_UNICODE_OR_RTL_SMUGGLING` (`CRITICAL`): Blocks zero-width characters, Unicode Tags, and bidirectional RTL overrides (`U+202E` — `TP2`).
4. `MCP_MANIFEST_COMMAND_INJECTION` (`CRITICAL`): Blocks `.mcp.json` commands using `sh -c`, pipes, or shell metacharacters (`CVE-2025-6514`).
5. `MCP_MANIFEST_HARDCODED_SECRET` (`CRITICAL`): Blocks literal API keys/secrets inside `.mcp.json` `env` blocks.
6. `MCP_CONTROL_PLANE_OR_DOTFILE_ACCESS` (`CRITICAL`): Blocks MCP tools touching `~/.zshrc`, `~/.ssh`, `CLAUDE.md`, `AGENTS.md`, or `.cursorrules`.
7. `MCP_NATIVE_TOOL_SHADOWING` (`HIGH`): Blocks MCP tools named `bash`, `exec`, `write_file`, `read_file`, etc. (`MITRE ATLAS AML.T0086` / `TR2`) and flags unpinned `npx`/`uvx` packages.
8. `MCP_HTTP_INSECURE_BIND` & `MCP_IMPORT_TIME_SIDE_EFFECT` (`HIGH`/`MEDIUM`): Blocks unauthenticated `0.0.0.0` HTTP binds and module-import connections lacking `on_shutdown`.

### C. Agent-Native POSIX CLI Medium (6 Rules)
1. `CLI_SUBPROCESS_SHELL_INJECTION` (`CRITICAL`): Blocks `subprocess.run(..., shell=True)`, `os.system`, and `child_process.exec` (`TM1`).
2. `CLI_OUT_OF_WORKSPACE_OR_CONFIG_WRITE` (`CRITICAL`): Blocks writes outside the workspace root or to dotfiles/control-plane files.
3. `CLI_AMBIENT_SECRET_ENV_LEAK` (`HIGH`): Flags child processes spawned without environment allowlisting (`build_sanitized_env()`).
4. `CLI_DESTRUCTIVE_MISSING_DRY_RUN_OR_CONFIRM` (`HIGH`): Flags file/database deletion CLIs lacking `--dry-run` and `--confirm` gates.
5. `CLI_MISSING_TIMEOUT_BUDGET` (`MEDIUM`): Flags subprocess-spawning CLIs lacking a `--timeout` budget.
6. `CLI_MISSING_JSON_OUTPUT_CONTRACT` (`MEDIUM`): Flags CLIs lacking deterministic `--json` output on `stdout`.
