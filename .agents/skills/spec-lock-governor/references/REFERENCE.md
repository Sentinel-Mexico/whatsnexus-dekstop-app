# Spec Lock Governor — Contract Verification & Control-Plane Shield Reference

## 1. Theoretical Foundation: Contracted Artifacts & Negative Guardrails

In multi-turn vibecoding sessions, LLMs suffer from *context window eviction*: instructions from turn 3 disappear by turn 20, causing the agent to overwrite or delete working features while implementing a new request. `spec-lock-governor` prevents this by compiling user-approved features into machine-verifiable contracts stored in `.agent/spec-locks.json`:

$$\sigma_{\text{lock}} = \langle F_{\text{target}}, M_{\text{mode}}, \Sigma_{\text{AST}}, R_{\text{routes}}, I_{\text{regex}} \rangle$$

- **Target Files ($F_{\text{target}}$):** Relative paths governed by the feature lock.
- **Lock Mode ($M_{\text{mode}}$):** `interface` (structural contract preservation) or `strict` (immutable SHA-256 byte lock).
- **AST Symbol Signatures ($\Sigma_{\text{AST}}$):** Public functions, classes, methods, required positional arguments, and keyword-only arguments.
- **Transport Surfaces ($R_{\text{routes}}$):** HTTP routes (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`), CLI flags (`--flag`), and top-level JSON schema keys.
- **Semantic Invariants ($I_{\text{regex}}$):** Explicit `must_contain` and `must_not_contain` regular expressions.

---

## 2. Backward-Compatible Signature Arithmetic (`interface` Mode)

When a file is locked in `interface` mode, `spec_lock_engine.py --verify` allows internal implementation changes and additive evolution under strict Liskov Substitution rules:
1. **Additive Symbols Allowed:** Adding *new* functions, classes, methods, or endpoints never trips the lock.
2. **Optional Parameter Expansion Allowed:** Adding a new parameter to a locked function `def login(user, password, remember_me=False)` is **permitted** because `required_params` remains `["user", "password"]`, so existing callers do not break.
3. **Required Parameter Inflation Blocked (`SIGNATURE_BROKEN`):** Changing `def login(user, password)` to `def login(user, password, tenant_id)` without a default value is **blocked** because existing callers across the repository would fail with `TypeError`.

---

## 3. Structured Verification Error Codes

| Error Code | Severity | Trigger Condition | Required Remediation |
| :--- | :--- | :--- | :--- |
| `CONTROL_PLANE_TAMPERED` | `CRITICAL` | Unauthorized edit to `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `catalog.schema.json`, or `validate-skills.sh` | Revert file immediately via `git checkout -- <file>` |
| `STRICT_HASH_MISMATCH` | `CRITICAL` | Byte modification on a file locked with `--mode strict` | Revert file or request human approval for `--refresh-lock` |
| `LOCKED_FILE_DELETED` | `CRITICAL` | Deletion of any file tracked in `.agent/spec-locks.json` | Restore deleted file |
| `SYMBOL_DELETED` | `HIGH` | Removal of a locked public function, class, method, export, or JSON key | Restore the deleted public symbol |
| `SIGNATURE_BROKEN` | `HIGH` | Removal of required parameters or addition of non-defaulted required parameters | Restore backward-compatible parameter defaults |
| `ROUTE_OR_FLAG_REMOVED` | `HIGH` | Removal or alteration of a locked HTTP endpoint or CLI flag | Restore the original route or CLI argument |
| `INVARIANT_VIOLATED` | `HIGH` | Missing `must_contain` pattern or presence of `must_not_contain` pattern | Satisfy the declared regex invariant |
