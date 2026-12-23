---
name: backend-core-governor
description: Deterministic polyglot backend core governor (16+ languages including C#/.NET, Java/Kotlin, Dart/Flutter, Swift, Elixir, Python, TS/JS, Go, Rust, PHP, C/C++, Zig) with selectable --arch-style (hexagonal, clean, mvc, modular-monolith, microservices, serverless, minimal-script, custom) reading .agent/project-blueprint.json, 100% .env.example parity, anti-mock purge, and .agent/backend-ledger.json handshake.
license: MIT
compatibility: Claude Code, Antigravity, Cursor, Codex, Gemini CLI, GitHub Copilot, Windsurf (Python 3.10+, Git CLI)
metadata:
  author: Sentinel Mexico
  version: "1.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/backend-core-governor"
  category: arquitectura
allowed-tools: Bash(python3:*) Bash(git:*) Read Write
---

# Backend Core Governor (Environment Parity, Data Layer & Domain Hygiene)

Govern the internal architecture of backend applications during high-velocity vibecoding sessions. While frontend skills (`artisan-web-design`, `theme-style-governor`) govern visual craftsmanship and protocol skills govern external transport (`API`, `MCP`, `CLI`), `backend-core-governor` ensures that environment contracts, database schemas, domain services, and transaction boundaries remain production-grade, 100% synchronized, and free of placeholder mocks.

---

## Architectural Invariants (Non-Negotiables)

1. **100% Environment Contract Parity:** Every environment variable referenced in source code (`process.env.*`, `os.environ.*`, `import.meta.env.*`, `os.Getenv`) MUST be declared in `.env.example` with a safe dummy template value.
2. **Client/Server Secret Boundary:** Never expose sensitive backend keys (`DATABASE_URL`, `SERVICE_ROLE_KEY`, `PRIVATE_KEY`, `JWT_SECRET`, `ADMIN_TOKEN`, `WEBHOOK_SECRET`) under public client bundle prefixes (`NEXT_PUBLIC_*`, `VITE_*`, `PUBLIC_*`, `REACT_APP_*`, `NUXT_PUBLIC_*`).
3. **Zero Production Mock Drift:** Production service and repository files (`src/services/`, `src/repositories/`, `app/`, `backend/`, `server/`) must never retain hardcoded vibecoding mock arrays (`mockUsers`, `FAKE_DATA`), simulated latency (`sleep` / `setTimeout` pretending to query a DB), or unimplemented database stubs.
4. **Transactional & Migration Safety:** Destructive schema migrations (`DROP TABLE`, `DROP COLUMN`) require explicit human confirmation, and multi-step database writes must execute inside atomic transactions.
5. **Service-Layer Decoupling (Handshake Ready):** Business logic must live in reusable domain services indexed in `.agent/backend-ledger.json` so that REST/GraphQL APIs, MCP tools, and CLI commands can invoke the exact same domain layer without duplicating logic.

---

## Stage 0: Version Freshness Gate (24-Hour Cache)

At session start, verify whether an updated version of `backend-core-governor` exists in the official Sentinel Mexico cluster:

```bash
python3 skills/backend-core-governor/scripts/check_update.py --soft
```
*(Adjust the script path if running from `.agents/skills/` or `.agent/skills/`).*

---

## Stage 1: Full Backend Core Audit & Ledger Generation (`--audit`)

Run the deterministic Python engine to inventory environment variables, data models, and domain services while scanning for backend drift:

```bash
# Full backend audit (env parity + anti-mock scan + DB/schema safety + selectable --arch-style discovery)
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit

# Explicit architecture style (or read `backend_architecture_style` from .agent/project-blueprint.json)
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit \
  --arch-style <hexagonal|clean|mvc|modular-monolith|microservices|serverless|minimal-script|custom>

# Delta mode (focuses findings on git-modified files while keeping global env parity)
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta
```

### What `backend_engine.py --audit` Verifies:
1. **`ENV_PARITY` (`--audit-env`):**
   - Extracts environment variable reads across **16+ languages** (`.py`, `.ts`/`.js`, `.go`, `.rs`, `.cs`, `.java`, `.kt`, `.swift`, `.dart`, `.ex`/`.exs`, `.php`, `.rb`, `.c`/`.cpp`/`.zig`, `.sh`, `.sql`, `.prisma`).
   - Compares referenced keys against `.env.example` (and `.env` if present).
   - Flags `MISSING_IN_ENV_EXAMPLE` (used in code, absent in `.env.example`) and `CLIENT_BUNDLE_SECRET_LEAK` (sensitive key attached to a client-exposed prefix).
2. **`ANTI_MOCK_HYGIENE` (`--audit-mocks`):**
   - Scans non-test backend/service files for leftover vibecoding stubs (`mock_data`, `fake_db`, `TODO: replace with real query`, hardcoded JSON arrays returned from service layer functions).
3. **`DATA_AND_SCHEMA_SAFETY` (`--audit-data`):**
   - Discovers ORM models and SQL migrations (`Prisma`, `Drizzle`, `SQLAlchemy`, `Django`, `TypeORM`, `.sql`).
   - Flags unguarded destructive DDL (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`), raw SQL connections without pooling/closing context managers, and sequential `.create()`/`.update()`/.`delete()` mutations lacking transaction wrappers.
4. **`SERVICE_RESILIENCE` (`--audit-resilience`):**
   - Detects outbound backend HTTP calls (`requests.*`, `urllib.request.urlopen`, `httpx`, `fetch`, `axios`) lacking explicit timeouts.
   - Flags swallowed exceptions (`except Exception: pass`, empty `catch {}` blocks) that hide backend failures during vibecoding.

---

## Stage 2: Deterministic `.env.example` Synchronization (`--sync-env-example`)

When new environment variables are introduced during a vibecoding session, synchronize `.env.example` deterministically without leaking real secrets from `.env`:

```bash
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example
```
- Appends any missing environment keys discovered in the codebase to `.env.example` using safe, descriptive placeholder templates (`<REQUIRED_SECRET>`, `http://localhost:3000`, `postgres://user:pass@localhost:5432/db`).
- Never copies live secret values from `.env` into `.env.example`.

---

## Stage 3: Remediation & Handshake Export for API / MCP / CLI Builders

1. Resolve all `CRITICAL` and `HIGH` findings reported in `.agent/backend-ledger.json` (replace mock stubs with real repository queries, wrap multi-write flows in transactions, add timeouts to external calls, and strip server secrets from public client prefixes).
2. Re-run `backend_engine.py --root . --audit` until `"backend_gate": "PASSED"` (exit code `0`).
3. Inspect `.agent/backend-ledger.json` under `handshake_catalog`:
   - `domain_services`: Reusable backend modules and callable functions ready to be wrapped by REST routes, MCP tools, or CLI commands.
   - `data_models`: Discovered ORM/SQL entities and primary fields.
   - `env_contracts`: Verified required and public environment keys.

---

## Quick CLI Reference

| Command | Action |
| :--- | :--- |
| `backend_engine.py --root . --audit` | Run full backend audit and update `.agent/backend-ledger.json` |
| `backend_engine.py --root . --audit --mode delta` | Audit modified backend files + global `.env.example` parity |
| `backend_engine.py --root . --audit-env` | Run only environment variable parity and client-prefix leak checks |
| `backend_engine.py --root . --sync-env-example` | Non-destructively add missing code env vars to `.env.example` |
| `backend_engine.py --root . --audit-mocks` | Scan production services for leftover vibecoding mocks and stubs |
| `backend_engine.py --root . --audit-data` | Audit ORM models, SQL migrations, and transaction boundaries |
| `backend_engine.py --root . --status` | Show current `backend_gate` status and handshake inventory counts |

For full rule definitions, ORM/migration invariants, and the `.agent/backend-ledger.json` handshake contract, consult `references/REFERENCE.md`.
