# Security & Performance Governor — Hunting Taxonomy & Ledger Reference

## 1. Multi-Phase Additive Audit Architecture

`sec-perf-governor` adapts coverage-led security auditing to high-velocity vibecoding:
1. **Reconnaissance & Trust Boundary Mapping:** Identifies `HTTP_ENDPOINT`, `CLI_OR_ARGV_INPUT`, `WEBHOOK_OR_RPC`, `AI_LLM_BOUNDARY`, and `FILE_OR_STORAGE_INGEST` surfaces across the codebase.
2. **Additive Coverage Ledger (`.agent/sec-perf-ledger.json`):** Tracks `node_sig` (16-char SHA-256) per file. Unchanged files carry forward their coverage state; rejected false positives are indexed in `rejected_fingerprints` so repeated runs remain signal-pure.
3. **Adversarial Candidate Falsification:** Every static detection starts as `"verdict": "candidate"`. The agent attempts to disprove reachability or boundary failure before promoting to `confirmed`, `needs_validation`, or `rejected`.

---

## 2. The 10 Security & Performance Hunting Classes

| Class ID | CWE / Tag | Primary Attack & Bottleneck Vectors |
| :--- | :--- | :--- |
| **1. `AI-AND-LLM`** | `CWE-94 / OWASP-LLM01` | Indirect prompt injection, unsanitized LLM output passed to `eval`/`exec`/shell/DOM, unvalidated tool-call arguments, system-prompt leakage |
| **2. `WEB-PROTOCOL-AND-AUTH`** | `CWE-287 / CWE-942` | Missing authentication middleware on state-changing routes, IDOR/BOLA tenant boundary bypass, wildcard CORS with credentials, JWT `alg: none` |
| **3. `DATA-ISOLATION-AND-SQLI`** | `CWE-89 / CWE-200` | String-interpolated SQL/NoSQL queries, cross-tenant cache bleed, PII/secret leakage in logs or error payloads |
| **4. `EXECUTION-AND-SHELL`** | `CWE-78 / CWE-94` | `subprocess` with `shell=True` on user input, `os.system`, `child_process.exec`, dynamic `eval()` / `new Function()` |
| **5. `CLIENT-SIDE-AND-DOM`** | `CWE-79 / CWE-1321` | `dangerouslySetInnerHTML`, `.innerHTML`, `v-html` without DOMPurify, `postMessage` without origin verification, prototype pollution (`__proto__`) |
| **6. `SUPPLY-CHAIN-AND-SECRETS`** | `CWE-798 / CWE-829` | High-entropy hardcoded API keys/tokens ($H \ge 3.65$), unpinned remote scripts, insecure CI/CD `pull_request_target` workflows |
| **7. `PROTOCOLS-AND-SERIALIZATION`** | `CWE-502 / CWE-918` | Unsafe `pickle`/`yaml.load`, SSRF via unvalidated webhook/fetch URLs, path traversal (`../`) in file readers |
| **8. `RESOURCE-EXHAUSTION-AND-IO`** | `PERF-BLOCKING-IO` | Synchronous file/process I/O (`readFileSync`, `execSync`) inside async request handlers or UI threads |
| **9. `RESOURCE-EXHAUSTION-AND-LATENCY`** | `PERF-N-PLUS-1-LOOP` | Network `fetch`, DB queries, or subprocess spawns inside `for`/`while` loops; $O(N^2)$ nested collection scans |
| **10. `RESOURCE-EXHAUSTION-AND-MEMORY`** | `CWE-1333 / PERF-LEAK` | Catastrophic backtracking regex (ReDoS), unbounded `SELECT *` / `.find({})` without pagination, `<100ms` timers or uncleaned listeners |

---

## 3. Aesthetic & UX Preservation Rules During Remediation

When fixing `PERF-*` or `CLIENT-SIDE-AND-DOM` findings:
- **Never strip visual craftsmanship:** Do not delete CSS animations, OKLCH color tokens, backdrop filters, or responsive layout containers created under `artisan-web-design` or `theme-style-governor`.
- **Hardware-Accelerated Substitutions:** If an animation or layout causes CPU thrashing, migrate layout-triggering properties (`top`, `left`, `width`, `height`) to compositor properties (`transform: translate3d()`, `opacity`) and add `will-change` or `contain: content`.

---

## 4. Polyglot Coverage & Context-Aware Runtime Profiles (`v1.1.0`)

`sec_perf_engine.py` scans 28 polyglot extensions (`.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs`, `.go`, `.rs`, `.php`, `.sh`, `.sql`, `.html`, `.vue`, `.svelte`, `.cs`, `.java`, `.kt`, `.kts`, `.swift`, `.dart`, `.rb`, `.ex`, `.exs`, `.c`, `.cpp`, `.h`, `.hpp`, `.zig`).

When `--runtime-context` is `cli` or `library` (or inferred in `auto` mode from `.agent/project-blueprint.json` or `CLI_OR_ARGV_INPUT` without `HTTP_ENDPOINT`), top-level `SYNC_IO_IN_RUNTIME` calls outside explicit loops and `async` blocks are suppressed automatically while keeping full checks inside loops and async handlers.
