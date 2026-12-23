# Vibe Verify Governor — Architecture, Security & Circuit Breaker Reference

## 1. Formal Contract Specification $S = \langle C, P, R, E \rangle$

- **Applicability Condition ($C$):** Triggered after any source file creation, modification, or refactor during vibecoding sessions, and strictly required as a pre-condition before `semver-governor` or `git-push-governor`.
- **Procedural Core ($P$):**
  1. Shadow Snapshot (`--snapshot`).
  2. Blast-Radius Resolution via `.agent/topology-index.json`.
  3. Static Anti-Slop, Merge-Conflict, Debugger, and High-Entropy Secret Firewall (`--audit-slop`).
  4. Polyglot Compilation & Type Gate (`--verify`).
  5. Timeout-Guarded Sandboxed Test Execution (`--test-cmd`).
  6. Circuit Breaker Evaluation & Rollback (`--rollback` / `--reset-circuit`).
- **Resource Interface ($R$):** Reads `.agent/topology-index.json`, writes `.agent/verify-ledger.json`, archives full logs into `.agent/recovery-vault/verify-<id>.log`.
- **Evaluation Criterion ($E$):** `.agent/verify-ledger.json` records `"last_verdict": "PASSED"` and `"circuit_state": "CLOSED"` with exit code `0`.

---

## 2. Circuit Breaker State Machine

| State | Condition to Enter | Allowed Agent Actions |
| :--- | :--- | :--- |
| **`CLOSED`** | Default state, or after `--verify` passes / `--rollback` / `--reset-circuit` | Normal code editing and verification runs |
| **`OPEN`** | `same_error_streak >= 2` (identical `error_fingerprint` twice in a row) OR `consecutive_failures >= 3` | **All blind code edits blocked.** Agent must execute `--rollback` or present Root-Cause Analysis and run `--reset-circuit --reason "..."` |

---

## 3. Anti-Slop & Security Firewall Rules

1. **`AI_TRUNCATION_PLACEHOLDER` (`HIGH`)**: Blocks lazy comments where an LLM elides code (`// ... rest of code`, `# ... existing implementation`).
2. **`UNIMPLEMENTED_STUB` (`MEDIUM`)**: Flags agent placeholder markers (`TODO: implement this`, `placeholder by agent`).
3. **`MERGE_CONFLICT_MARKER` (`CRITICAL`)**: Detects unresolved Git conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).
4. **`LEFTOVER_DEBUGGER` (`HIGH`)**: Blocks leftover interactive debuggers (`debugger;`, `breakpoint()`, `pdb.set_trace()`).
5. **`HIGH_ENTROPY_HARDCODED_SECRET` (`CRITICAL`)**: Calculates Shannon entropy ($H \ge 3.65$) on string literals assigned to sensitive identifiers (`api_key`, `secret`, `token`, `password`).
6. **`BROKEN_INTERNAL_IMPORT` (`HIGH`)**: Cross-references `.agent/topology-index.json` to block unresolved local imports before runtime.
