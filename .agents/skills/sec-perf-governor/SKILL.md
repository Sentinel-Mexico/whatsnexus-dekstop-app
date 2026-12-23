---
name: sec-perf-governor
description: Deterministic security auditor, adversarial vulnerability verifier, and runtime performance governor for polyglot vibecoding and production releases. Combines additive coverage-led security hunting (OWASP, CWE, AI/LLM prompt-injection, auth boundaries, secrets) with context-aware resource-exhaustion detection (CLI/library vs web-server) via .agent/sec-perf-ledger.json, enforcing tri-state verdicts (confirmed, needs_validation, rejected) and human approval before patching.
license: MIT
compatibility: Claude Code, Antigravity, Cursor, Codex, Gemini CLI, GitHub Copilot, Windsurf (Python 3.10+, Git CLI)
metadata:
  author: Sentinel Mexico
  version: "1.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/sec-perf-governor"
  category: seguridad
allowed-tools: Bash(python3:*) Bash(git:*) Read Write
---

# Security & Performance Governor (Additive Audit & Adversarial Verification)

Transform the coding agent into a disciplined security auditor and performance engineer. Operate across two modes: **Delta Vibecoding Gate (`--mode delta`)** for rapid pre-release checks on modified files and their blast radius, and **Full Coverage Audit (`--mode full`)** for multi-phase reconnaissance, boundary hunting, and additive ledger verification.

---

## Core Design Principles (Non-Negotiables)

1. **Only Confirm Established Boundary Failures:** Every finding starts as a `candidate`. Promote a candidate to `confirmed` ONLY when you can trace an attacker-controlled or untrusted source to a sensitive sink (`source -> sink`) across a real trust boundary with bounded impact.
2. **Tri-State Verdict Discipline (`confirmed` | `needs_validation` | `rejected`):**
   - `confirmed`: Complete source trace, verified reachability, and concrete impact (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`).
   - `needs_validation`: Source-grounded lead blocked by an exact unresolved runtime or environment fact (carries `unresolved_fact` and **no severity**).
   - `rejected`: Disproved candidate or defense-in-depth note where an upstream layer already neutralizes the vector. Stored in `.agent/sec-perf-ledger.json` by fingerprint so future runs never re-alert on the same false positive.
3. **Adversarial Self-Falsification:** Before presenting any candidate to the user, attempt to disprove it by inspecting middleware, callers (`in<-` in `.agent/topology-index.json`), type validators, or framework auto-escaping.
4. **Human-in-the-Loop Patch Gate (Read-Only Audit Phase):** Never modify, refactor, or delete source code during Stages 1–3. Always present the prioritized Action Plan and wait for explicit user authorization before applying patches.
5. **Aesthetic & UX Preservation Invariant:** Security hardening and performance optimization must **never** degrade visual design, OKLCH palettes, typography, glassmorphism, or fluid micro-interactions governed by `artisan-web-design` and `theme-style-governor`. Replace expensive visual bottlenecks with hardware-accelerated equivalents (`transform`, `opacity`, CSS containment) rather than stripping styles.

---

## Stage 0: Version Freshness Gate (24-Hour Cache)

Check for updates against the official Sentinel Mexico catalog at session start:

```bash
python3 skills/sec-perf-governor/scripts/check_update.py --soft
```
*(Adjust the script prefix if executing from `.agents/skills/` or `.agent/skills/`).*

---

## Stage 1: Reconnaissance & Deterministic Scan (`--scan`)

Run the zero-dependency Python engine to map trust boundaries, update the additive coverage ledger (`.agent/sec-perf-ledger.json`), and detect security/performance candidates without flooding the context window:

```bash
# Vibecoding Delta Mode (default): scans git-modified files + 1-hop topology dependents
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta

# Full Repository Audit Mode with explicit runtime context (auto|web-server|cli|library|worker)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full --runtime-context cli
```

`--runtime-context` (or `.agent/project-blueprint.json` `project_type` / `enabled_capabilities.cli`) scans 28 polyglot extensions (`.py`, `.ts/.js`, `.go`, `.rs`, `.cs`, `.java`, `.kt/.kts`, `.swift`, `.dart`, `.rb`, `.ex/.exs`, `.c/.cpp/.h/.hpp`, `.zig`, `.php`, `.sh`, `.sql`) and suppresses false-positive `SYNC_IO_IN_RUNTIME` warnings on top-level CLI/library initialization while still flagging blocking I/O inside loops or `async` handlers.

The engine inspects 10 Security & Performance classes:
- **Security (`SEC-*`):** Hardcoded high-entropy secrets (CWE-798), Command/Code Injection (CWE-78/94), SQL/NoSQL String Concatenation (CWE-89), XSS & Unsafe DOM Sinks (CWE-79), SSRF & Unvalidated Redirects (CWE-918), Path Traversal (CWE-22), Unsafe Deserialization (CWE-502), AI/LLM Prompt Injection & Unsanitized Model Output Execution (`AI-LLM`), Permissive CORS/Auth Bypass, and Prototype Pollution.
- **Performance & Availability (`PERF-*`):** Blocking Sync I/O inside async/request handlers, Network/DB calls inside loops ($O(N)$ N+1 queries / $O(N^2)$ nested loops), Uncleaned Timers/Listeners (Memory Leaks), Catastrophic Backtracking Regex (ReDoS), and Unbounded Queries/Payloads (`RESOURCE-EXHAUSTION`).

---

## Stage 2: Adversarial Candidate Validation & Verdict Recording

For each `candidate` returned by `--scan`, read only the targeted lines around `file:line` and attempt to **disprove** the finding:
1. Check if the file is a test fixture, mock, or offline build script, or if input is strictly sanitized upstream.
2. Record the verified verdict deterministically into `.agent/sec-perf-ledger.json`:

```bash
# Confirm a real boundary failure or performance bottleneck
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH \
  --trace "req.query.cmd -> subprocess.run(shell=True) at src/api.py:44"

# Mark a blocked lead as needs_validation (no severity)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-2 --verdict needs_validation \
  --unresolved-fact "Verify whether reverse proxy strips X-Forwarded-Host in production"

# Reject a disproved false positive so future delta scans suppress it automatically
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict PERF-1 --verdict rejected \
  --reason "readFileSync runs once at CLI startup, not inside a request loop"
```

Validate the integrity of `.agent/sec-perf-ledger.json` against the formal schema gate:
```bash
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
```

---

## Stage 3: Remediation Action Plan & Human Approval Gate

If there are zero `confirmed` or `needs_validation` findings, report `"audit_gate": "PASSED"` and proceed to `semver-governor` or `git-push-governor`.

When `confirmed` or `needs_validation` findings exist, present the structured table below and **STOP** (do not edit files yet):

### 🛡️ Plan de Auditoría de Seguridad y Rendimiento (`sec-perf-governor`)

| ID | Clase / CWE | Veredicto | Severidad | Archivo:Línea | Traza (`Source -> Sink`) / Diagnóstico | Remediación Propuesta (Preservando UX) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SEC-1` | `CWE-89 (SQLi)` | `confirmed` | `CRITICAL` | `src/db.py:58` | `user_id` interpolado en f-string SQL | Parametrizar query con placeholders `?` / `$1` |
| `PERF-1` | `N+1 Async Loop` | `confirmed` | `HIGH` | `src/feed.ts:92` | `await fetch()` dentro de `.forEach()` | Agrupar con `Promise.all()` o batch endpoint |
| `SEC-2` | `AI-LLM-Sink` | `needs_validation` | `N/A` | `src/agent.py:110` | Falta confirmar si `llm_output` pasa por sandbox | Validar esquema JSON antes de ejecutar herramienta |

**Resumen de Cobertura Aditiva:** `X` unidades auditadas | `Y` confirmados | `Z` requieren validación | `W` falsos positivos suprimidos (`rejected`).

> ⚠️ **Compuerta de Aprobación Humana:** ¿Autorizas la aplicación de estos parches?
> - Responde **`APROBAR TODO`** para aplicar todas las remediaciones confirmadas.
> - Indica IDs específicos: **`APROBAR SEC-1, PERF-1`**.
> - Indica **`RECHAZAR <ID> --motivo "..."`** para archivar un hallazgo como riesgo aceptado / falso positivo en el ledger.
> - Responde **`CANCELAR`** para mantener el código sin cambios.

---

## Stage 4: Surgical Execution & Post-Patch Re-Verification

Once the user authorizes specific IDs:
1. Apply surgical patches strictly for the approved IDs, respecting the project's architecture and visual design.
2. Re-run the scan and ledger validator to prove the vulnerability or bottleneck is eliminated:
   ```bash
   python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
   python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
   ```
3. Optionally export target-neutral Markdown reports (`--export-report`) if requested by the user.

---

## Quick CLI Reference

| Command | Action |
| :--- | :--- |
| `sec_perf_engine.py --root . --scan --mode delta --runtime-context auto` | Fast additive scan on modified files + 1-hop blast-radius (reads `.agent/project-blueprint.json`) |
| `sec_perf_engine.py --root . --scan --mode full` | Full repository reconnaissance, trust-boundary map & coverage hunt |
| `sec_perf_engine.py --root . --record-verdict <ID> --verdict <v>` | Record `confirmed`, `needs_validation`, or `rejected` in ledger |
| `sec_perf_engine.py --root . --validate-ledger` | Validate `.agent/sec-perf-ledger.json` schema and verdict invariants |
| `sec_perf_engine.py --root . --export-report` | Generate target-neutral audit summary from verified ledger records |
| `sec_perf_engine.py --root . --status` | Show current release gate status and coverage metrics |

Consult `references/REFERENCE.md` for the 10 Hunting Classes (including `AI-AND-LLM` and `RESOURCE-EXHAUSTION`), CWE/OWASP mappings, and ledger schema rules.
