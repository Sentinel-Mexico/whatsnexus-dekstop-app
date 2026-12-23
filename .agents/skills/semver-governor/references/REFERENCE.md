# Semantic Versioning Governor (v2.0.0) — Technical Reference

## 1. Classification Decision Matrix

| Modification Type | Compatibility | Target Level | Before | After |
| :--- | :--- | :--- | :--- | :--- |
| Bug fix, hotfix, edge-case guard | Backward-compatible | `patch` | `2.1.0` | `2.1.1` |
| UI/CSS polish, copy or typo fix | Backward-compatible | `patch` | `2.1.0` | `2.1.1` |
| Internal refactoring / perf tuning | Backward-compatible | `patch` | `2.1.0` | `2.1.1` |
| Patch/minor dependency update | Backward-compatible | `patch` | `2.1.0` | `2.1.1` |
| New feature, skill, or CLI command | Backward-compatible | `minor` | `2.1.1` | `2.2.0` |
| New locale dictionary (`i18n`) | Backward-compatible | `minor` | `2.1.1` | `2.2.0` |
| Additive API endpoint or optional prop | Backward-compatible | `minor` | `2.1.1` | `2.2.0` |
| Framework or architecture rewrite | Breaking change | `major` | `2.2.0` | `3.0.0` |
| Removed/renamed public API or CLI flag | Breaking change | `major` | `2.2.0` | `3.0.0` |
| Incompatible DB/schema migration | Breaking change | `major` | `2.2.0` | `3.0.0` |
| Pre-beta graduation (`0.x.x` -> prod) | Milestone graduation | `any` | `0.9.4` | `1.0.0` |
| Pre-release channel iteration | Staging preview | `prerelease` | `2.2.0-beta.1` | `2.2.0-beta.2` |
| Pre-release finalization | Stable promotion | `finalize` | `2.2.0-beta.2` | `2.2.0` |

---

## 2. Polyglot Manifest Priority & Synchronization
`scripts/semver_bump.py` detects and updates all present root manifests atomically:
1. `package.json` (Node.js / TypeScript / Electron / Frontend / Skills Catalog)
2. `pyproject.toml` (Python PEP 621 / Poetry / Hatch)
3. `Cargo.toml` (Rust)
4. `composer.json` (PHP)
5. `version.txt` & `VERSION` (Plaintext universal version markers)

If `skills/version-sync/scripts/sync_version.py` exists in the repository, `semver_bump.py` automatically triggers `--sync` after updating the primary manifest so that README badges, UI footers, and constants stay in 100% parity.

---

## 3. Anti-Inflation Task-Cycle Ledger (`.agent/semver-ledger.json`)
To prevent version inflation during multi-step sessions:
- Every bump records `head_commit`, `base_version`, `new_version`, and `level` in `.agent/semver-ledger.json`.
- If the agent invokes `--bump` again before a new commit is created, the engine returns `"status": "guarded"` (`CYCLE_ALREADY_BUMPED`) instead of incrementing a second time.
- Passing `--reclassify` recalculates the target version cleanly from `base_version`.
- Passing `--rollback` restores all manifests to `base_version` and clears the active cycle.
