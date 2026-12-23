# Git Push & Dual-Changelog Governor (v2.0.0) — Technical Reference

## 1. Branch & Changelog Routing Matrix

| User Selection | CLI Flag | Changelog(s) Updated | Pre-Push Hooks | Git Commit & Network Action | Ledger Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dev` | `--execute dev` | `changelog-dev.md` | `version-sync`, `repo-graph-index` | Atomic commit + `git push -u origin dev` | Closes active cycle |
| `main` | `--execute main` | `changelog.md` | `version-sync`, `repo-graph-index` | Atomic commit + `git push -u origin main` | Closes active cycle |
| `Todos` (`all`) | `--execute both` | `changelog-dev.md` & `changelog.md` | `version-sync`, `repo-graph-index` | Atomic commit + branch sync + push `dev` & `main` | Closes active cycle |
| Custom `<branch>` | `--execute <branch>` | `changelog-dev.md` | `version-sync`, `repo-graph-index` | Atomic commit + `git push -u origin <branch>` | Closes active cycle |
| `Ninguno` (`none`) | `--execute none` | None | None | Aborted (changes remain local) | Keeps cycle open |

---

## 2. Neural Handshake with `semver-governor` (`.agent/semver-ledger.json`)
`push_governor.py` consumes the active ledger entry written by `semver-governor` v2.0.0:
- Automatically extracts `new_version`, `level` (`patch`, `minor`, `major`, `finalize`), `reason`, and `suggested_commit_message`.
- Eliminates redundant LLM prompt tokens and guarantees 100% consistency between the version manifest, commit log, and changelog headers.
- Once `git push` succeeds, `push_governor.py` archives `active_cycle` into `history` with `pushed_at`, `pushed_branches`, and `release_commit`, unlocking the repository for the next task cycle.

---

## 3. Idempotent Keep-a-Changelog Engine
- If `## [X.Y.Z]` already exists in `changelog.md` or `changelog-dev.md` (e.g., after a `--reclassify` or retry), the engine replaces the section in-place using multiline regex matching instead of duplicating headers.
- Combines uncommitted working-tree file summaries with Git commit logs since the last tag (`git describe --tags --abbrev=0`).
