---
name: vibe-verify-governor
description: Deterministic runtime verification gate (shell=False sandboxed runner + sanitized env), anti-hallucination firewall, circuit-breaker rollback governor, strict ub-mode 3-phase discipline (CRAP < 10 gate, minimal-edit diff churn, assertion strength, shadow mutation testing), DRY checks, polyglot TDD scaffolding (Python, TS/JS, Go _test.go, Rust #[cfg(test)]), root smoke builds, and flexible E2E (Playwright, Cypress, or --e2e-cmd) via .agent/verify-ledger.json.
license: MIT
compatibility: Claude Code, Antigravity, Cursor, Codex, Gemini CLI, GitHub Copilot, Windsurf (Python 3.10+, Git CLI)
metadata:
  author: Sentinel Mexico
  version: "1.4.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/vibe-verify-governor"
  category: calidad
allowed-tools: Bash(python3:*) Bash(git:*) Read Write
---

# Vibe Verify Governor (Runtime Gate & Circuit Breaker)

Enforce deterministic code verification, anti-slop hygiene, blast-radius compilation checks, and circuit-breaker rollback protection during high-velocity vibecoding sessions. Never declare a feature complete or invoke `semver-governor` until `vibe-verify-governor` emits a `"verdict": "PASSED"` stamp in `.agent/verify-ledger.json`.

---

## Governing Invariants (Non-Negotiables)

1. **No Unverified Completion Claims:** Never tell the user a task is finished, fixed, or ready for release without running `verify_engine.py --verify` and receiving exit code `0`.
2. **Zero AI-Truncation or Slop Placeholders:** Modified files must not contain lazy ellipsis comments (`// ... rest of code`, `# ... existing implementation`), unresolved Git conflict markers, leftover `breakpoint()`/`debugger;` statements, or high-entropy hardcoded secrets.
3. **Circuit Breaker Compliance:** If `.agent/verify-ledger.json` reports `"circuit_state": "OPEN"`, you are **strictly forbidden** from making another speculative code edit. You must either restore the last green snapshot (`--rollback`) or present a root-cause diagnosis to the user before resetting the circuit (`--reset-circuit`).
4. **Blast-Radius Awareness:** Verification automatically inspects modified files plus their 1-hop inbound dependents (`in<-`) from `.agent/topology-index.json` when available.
5. **Token-Conscious Logs:** Full test and compiler outputs are archived in `.agent/recovery-vault/<id>.log`. Read only the structured JSON digest returned by `verify_engine.py`; restore specific line spans on demand if needed.

---

## Stage 0: Version Freshness Gate (24-Hour Cache)

At session start, verify whether a newer version of `vibe-verify-governor` is available in the official Sentinel Mexico cluster:

```bash
python3 skills/vibe-verify-governor/scripts/check_update.py --soft
```
*(Adjust the script prefix if executing from `.agents/skills/` or `.agent/skills/`).*

---

## Stage 1: Pre-Flight Atomic Snapshot (Before Multi-File Edits)

Before performing complex refactors, schema changes, or multi-file vibecoding iterations, capture a non-destructive Git shadow snapshot:

```bash
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"
```
- Stores an immutable Git commit object hash in `.agent/verify-ledger.json` without dirtying the branch history or interrupting the working tree.

---

## Stage 2: Deterministic Verification Gate (`--verify`)

After writing or modifying code, execute the verification engine:

```bash
# Standard verification (anti-slop firewall + AST/syntax compile + blast-radius check)
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify

# Full verification including timeout-guarded test suite or smoke command
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --test-cmd "pytest -q" --timeout 60
```

### Verification Pipeline Phases Executed by `--verify`:
1. **Target & Blast-Radius Resolution:** Identifies touched files via `git status --porcelain` and resolves 1-hop inbound dependents (`in<-`) from `.agent/topology-index.json`.
2. **Anti-Slop & Security Firewall (`--audit-slop`):** Scans touched files for truncation placeholders, merge conflict markers, leftover debuggers, and hardcoded credentials.
3. **Polyglot Compilation & Syntax Gate:**
   - **Python (`.py`)**: `ast.parse` + `py_compile` bytecode verification.
   - **JavaScript / TypeScript (`.js`, `.mjs`, `.ts`, `.tsx`)**: `node --check` for JS and `tsc --noEmit` when `tsconfig.json` and TypeScript compiler are present.
   - **JSON / Schemas (`.json`)**: Strict `json.loads` validation.
   - **Shell (`.sh`)**: `bash -n` POSIX syntax validation.
   - **Rust / Go (`.rs`, `.go`)**: `cargo check` / `go vet` when manifests exist.
4. **Sandboxed Test Execution (Optional `--test-cmd`):** Runs commands strictly via `shell=False` + `shlex.split(cmd)` with a sanitized environment (stripping `SECRET`/`PRIVATE_KEY`/`PASSWORD`/`TOKEN`/`API_KEY`) and hard timeout (`--timeout`, default `60`s), archiving logs in `.agent/recovery-vault/`.

---

## Stage 2.5: Clean Code, Cyclomatic Complexity & CRAP < 10 Refactoring Gate (`--audit-clean`)

1. **3-Phase Clean Engineering Discipline (`Make it Work -> Make it Right -> Verify Contract`):**
   - **Phase 1 (Make it Work & Lock):** Achieve functional correctness, freeze public signatures via `spec-lock-governor --lock --mode interface`, and capture `verify_engine.py --snapshot`.
   - **Phase 2 (Make it Right — Surgical Refactor):** Run `verify_engine.py --root . --audit-clean` to locate technical-debt hotspots without reading full files:
     - **McCabe Cyclomatic Complexity (`CC <= 10`):** Decompose functions exceeding `CC > 10` into focused pure helpers.
     - **CRAP Score (`CRAP < 10`):** $\mathrm{CRAP}(m) = CC(m)^2 \times (1 - \mathrm{cov}(m))^3 + CC(m)$. Functions with $\mathrm{CRAP} \ge 30$ (or `CC > 10` lacking unit tests) require helper extraction or unit test coverage.
     - **Structural Hygiene & DRY:** Flags functions `> 65` lines, nesting depth `> 4`, parameter arity `> 6`, unreachable code after `return`/`raise` (`DEAD_UNREACHABLE_CODE`), and 8-line duplicated blocks (`DRY_DUPLICATE_CODE_BLOCK`).
   - **Phase 3 (Closed-Loop Verification):** Re-run `verify_engine.py --root . --verify --audit-clean` and `spec_lock_engine.py --root . --verify` to prove complexity dropped while 100% of public contracts and tests pass.

---

## Stage 2.6: Closed-Loop TDD Workflow, Root Smoke Build & Playwright E2E Gate (`tdd-qa-governor` Integration)

1. **Strict TDD Cycle (`Red -> Green -> Refactor` & Test Pairing `--audit-tdd`):**
   - When implementing new features or fixing bugs, enforce test-first or same-turn unit test parity.
   - Run `verify_engine.py --root . --audit-tdd` to verify every modified production file has a paired unit test file (`test_<name>.py`, `<name>.test.ts`, `<name>.spec.tsx`) and that its public symbols appear in tests.
   - If a modified module lacks a unit test file, scaffold a deterministic test harness immediately:
     ```bash
     python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --scaffold-test <relative/path/to/module>
     ```
2. **Root-Deployable Smoke Build Gate (`--smoke-build`):**
   - Following the Sentinel Mexico **Root-Deployable First** golden rule, every project must compile and build cleanly from the repository root (`/`).
   - Execute `verify_engine.py --root . --smoke-build` to run `npx tsc --noEmit` + `npm run build` (or native Cargo/Go/Python root build), archiving verbose bundler output into `.agent/recovery-vault/` and recording `last_smoke_build` in `.agent/verify-ledger.json`.
3. **Closed-Loop Flexible E2E Terminal Gate (`--e2e`, `--scaffold-e2e` & `--e2e-cmd`):**
   - Supports Playwright (`playwright.config.*`), Cypress (`cypress.config.*`), or any custom runner specified via `--e2e-cmd "<cmd>"` (executed with `shell=False`):
     ```bash
     # Scaffold a hardened Playwright E2E smoke spec trapping console.error, pageerror & HTTP >= 500
     python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --scaffold-e2e

     # Run Playwright/Cypress auto-detected E2E suite or custom --e2e-cmd
     python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --e2e
     python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --e2e --e2e-cmd "npx cypress run"
     ```
   - `--scaffold-test <file>` also generates polyglot test skeletons for **Go** (`_test.go`) and **Rust** (`#[cfg(test)]`) alongside Python and TypeScript/JavaScript.
4. **Combined Circuit-Breaker Gate:** Combine `--verify --smoke-build --audit-tdd --e2e` so any smoke-build or Playwright E2E failure records an `error_fingerprint` in `.agent/verify-ledger.json` and trips the Circuit Breaker automatically on repeated loops.

---

## Stage 2.7: Strict `ub-mode` Engineering Gate (`--ub-gate` & `--mutate-check`)

1. **The 3-Phase `ub-mode` Protocol:**
   - **Phase 1 — First Make it Work (Root Cause & Minimal Edit):** Identify the exact root cause, write or update the failing unit test, and apply the smallest possible localized code change (`--audit-minimal-edit` blocks unconstrained full-file rewrites where `>65%` of an existing `>100`-line file is churned).
   - **Phase 2 — Then Make it Right (Strict `CRAP < 10` & `DRY = 0`):** Every created or modified function must achieve **`CRAP < 10`** ($\mathrm{CRAP}(m) = CC^2 \times (1 - \mathrm{cov})^3 + CC < 10$) and zero duplicated 8-line blocks (`DRY_DUPLICATE_CODE_BLOCK = 0`).
   - **Phase 3 — Practice & Mutation Verification (`--audit-assertions` & `--mutate-check`):**
     - Unit tests must never be hollow placeholders (`assert True`, `assert 1 == 1`, `expect(true).toBe(true)`, or zero-assertion test functions).
     - Run lightweight shadow mutation testing on critical business logic to prove tests kill boundary/operator mutants:
       ```bash
       # Run complete ub-mode quality gate (Minimal Edit + Strict CRAP < 10 + DRY + Assertion Strength)
       python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate

       # Run lightweight shadow mutation test against a target file and test command
       python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . \
         --mutate-check src/domain/service.py --test-cmd "pytest -q"
       ```

---

## Stage 3: Circuit Breaker & Failure Recovery Protocol

Inspect the JSON output from `verify_engine.py`:

### Case A: `"verdict": "PASSED"` (Exit Code `0`)
- The engine resets `consecutive_failures` to `0`, sets `"circuit_state": "CLOSED"`, and writes a cryptographic verification stamp (`tree_sig` + `git_head` + `verified_at`) in `.agent/verify-ledger.json`.
- You may now proceed to `token-economy-governor --sync`, `semver-governor`, `version-sync`, `readme-generator`, or `git-push-governor`.

### Case B: `"verdict": "FAILED"` & `"circuit_state": "CLOSED"` (Exit Code `1`)
- Read the `failures` array and `digest` in the JSON payload.
- Apply a surgical fix addressing the exact file and line number reported, then re-run `--verify`.

### Case C: `"verdict": "TRIPPED"` & `"circuit_state": "OPEN"` (Exit Code `2`)
The circuit breaker trips automatically when the same `error_fingerprint` fails **2 consecutive times** or total consecutive failures reach **3**:
1. **STOP EDITING IMMEDIATELY.** Further verification runs or speculative patches are blocked while the circuit is `OPEN`.
2. **Option 1 — Rollback to Last Known Good State (Recommended):**
   ```bash
   python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
   ```
   Restores tracked modified files to the last snapshot stored in `.agent/verify-ledger.json` and resets the circuit to `CLOSED`.
3. **Option 2 — Root-Cause Diagnosis & Circuit Reset:**
   Explain the exact failure fingerprint and root cause to the user, confirm the new strategy, and unlock the circuit:
   ```bash
   python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "Identified missing mock fixture in auth test"
   ```

---

## Quick CLI Reference

| Command | Action |
| :--- | :--- |
| `verify_engine.py --root . --status` | Inspect current circuit state, last verdict, and active snapshot |
| `verify_engine.py --root . --snapshot "<label>"` | Create a non-destructive Git shadow checkpoint before edits |
| `verify_engine.py --root . --audit-slop` | Run only the anti-truncation, conflict, debugger, and secret firewall |
| `verify_engine.py --root . --audit-clean` | Run McCabe CC, CRAP < 10, dead-code, nesting, and DRY duplication audit |
| `verify_engine.py --root . --audit-minimal-edit` | Detect unconstrained full-file rewrites (`>65%` churn on `>100`-line files) |
| `verify_engine.py --root . --audit-assertions` | Audit tests for zero-assertion specs and tautologies (`assert True`, `1 == 1`) |
| `verify_engine.py --root . --ub-gate` | Execute strict 3-phase `ub-mode` gate (`CRAP < 10`, `DRY = 0`, minimal edit, assertions) |
| `verify_engine.py --root . --mutate-check <f> --test-cmd "<c>"` | Run shadow mutation test flipping operators & restoring exact bytes |
| `verify_engine.py --root . --audit-tdd` | Verify paired unit test files and public symbol coverage (`TDD_PAIRING_GAP`) |
| `verify_engine.py --root . --scaffold-test <file>` | Auto-generate deterministic `unittest`/`vitest` stub for a source module |
| `verify_engine.py --root . --smoke-build` | Execute root-deployable smoke build (`tsc --noEmit` + `npm run build` / native) |
| `verify_engine.py --root . --scaffold-e2e` | Scaffold hardened Playwright E2E smoke spec (`tests/e2e/smoke.spec.ts`) |
| `verify_engine.py --root . --e2e` | Execute headless Playwright E2E suite in closed terminal loop |
| `verify_engine.py --root . --verify` | Run full static + polyglot compilation gate on modified & blast-radius files |
| `verify_engine.py --root . --verify --smoke-build --audit-tdd --e2e` | Combined runtime gate feeding smoke build & E2E errors into Circuit Breaker |
| `verify_engine.py --root . --verify --audit-clean` | Run full verification gate together with clean-code complexity & DRY report |
| `verify_engine.py --root . --verify --test-cmd "<cmd>"` | Run full gate + timeout-guarded test runner with recovery-vault digest |
| `verify_engine.py --root . --rollback` | Restore working tree to last snapshot and close circuit breaker |
| `verify_engine.py --root . --reset-circuit --reason "<msg>"` | Manually close an `OPEN` circuit after documenting root cause |

For deep details on error fingerprinting, security boundaries, and `.agent/verify-ledger.json` schema, read `references/REFERENCE.md`.
