---
name: semver-governor
description: Polyglot Semantic Versioning (SemVer 2.0.0) and release lifecycle governor (v2.1.0). Deterministically analyzes git diff impact, recommends and executes MAJOR.MINOR.PATCH or pre-release bumps across package.json, pyproject.toml, Cargo.toml, pubspec.yaml, composer.json, version.txt, and .agent/semver-ledger.json without forcing package.json, enforces the post-1.0.0 milestone, prevents version inflation, and coordinates with version-sync and git-push-governor.
license: MIT
compatibility: Universal (Python 3.10+, Git CLI — Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf)
metadata:
  author: "Sentinel Mexico"
  version: "2.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/semver-governor"
  category: release-and-version-governance
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Semantic Versioning Governor (SemVer 2.0.0) Protocol

Govern project versioning strictly adhering to `MAJOR.MINOR.PATCH` (and optional pre-release/build metadata) using deterministic code execution to avoid LLM arithmetic errors, file corruption, or token waste.

---

## Activation Precondition & Anti-Inflation Gate
1. **End-of-Cycle Execution ONLY:** Invoke this skill **strictly at the conclusion of a task or prompt cycle** after all code edits and QA validations (`test-qa-runner`) have passed. NEVER trigger version bumps on intermediate micro-edits.
2. **One Bump Per Task Cycle:** The engine records an active cycle in `.agent/semver-ledger.json` tied to the current `HEAD` commit. If you need to adjust the bump severity during the same cycle (e.g., upgrading a `patch` to `minor`), pass `--reclassify` instead of stacking multiple increments.

---

## Stage 0: Version Freshness Gate (Self-Update Check)
Before running the versioning workflow, verify if a newer version of `semver-governor` exists in the official Sentinel Mexico cluster (cached for 24 hours):

```bash
python3 skills/semver-governor/scripts/check_update.py
```
*(Adjust the script path if installed inside `.agent/skills/` or `.agents/skills/`).*
- If `"update_available": true`, pause and ask the user:
  *"⚠️ Se detectó una nueva versión de la skill `semver-governor` (v`<latest>` disponible, instalada v`<current>`). ¿Deseas actualizarla antes de continuar? [S/N]"*

---

## Stage 1: Deterministic Impact Analysis & Manifest Discovery
Never load entire source files into context just to decide a version bump. Run the heuristic impact analyzer:

```bash
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact
```

The script inspects staged/unstaged Git diffs, public symbol changes, and file additions/deletions, returning a compact JSON payload:
- `recommended_level`: `"patch"` | `"minor"` | `"major"` | `"none"`
- `confidence`: numeric confidence score
- `reasons`: list of concrete technical signals detected
- `stats`: counts and samples of added, modified, and deleted files

If `has_changes` is `false`, skip the bump and proceed directly.

---

## Stage 2: SemVer Classification Hierarchy

Validate the script's `recommended_level` against the user's request intent using these strict production rules:

1. **PATCH INCREMENT (`MAJOR.MINOR.PATCH+1` — e.g., `2.1.0` -> `2.1.1`):**
   - **Scope:** Backward-compatible fixes and internal optimizations that do not alter public interfaces.
   - **Use Cases:** Bug fixes, security patches, minor UI/CSS tweaks, internal refactoring, performance optimizations, documentation updates, or minor dependency patches.
2. **MINOR INCREMENT (`MAJOR.MINOR+1.0` — e.g., `2.1.1` -> `2.2.0`):**
   - **Scope:** New backward-compatible features or capabilities. Resets `PATCH` to `0`.
   - **Use Cases:** Adding a new agent skill/tool, introducing a new UI screen or settings menu, adding a new locale/language, or adding new API endpoints/CLI flags without breaking existing callers.
3. **MAJOR INCREMENT (`MAJOR+1.0.0` — e.g., `2.2.0` -> `3.0.0`):**
   - **Scope:** Drastic or incompatible breaking changes. Resets both `MINOR` and `PATCH` to `0`.
   - **Use Cases:** Architectural migrations (e.g., PyQt6 to Electron/Tauri), complete UX overhauls breaking existing flows, removal/renaming of public exports or CLI contracts, or incompatible database schema migrations.
4. **PRE-RELEASE & MILESTONE RULES:**
   - **Production Milestone (`>= 1.0.0`):** Any project currently below `1.0.0` (`0.x.x` beta phase) automatically graduates to `1.0.0` upon its first production bump. Never downgrade below `1.0.0`.
   - **Pre-Release Channels (`--prerelease [alpha|beta|rc]`):** Use only when the user explicitly requests a staging/preview version (e.g., `2.2.0-beta.1`). Use `--finalize` to promote a pre-release to a clean production release (`2.2.0`).

---

## Stage 3: Atomic Multi-Manifest Execution

Execute the deterministic bumper with the chosen level and a concise technical reason:

```bash
python3 skills/semver-governor/scripts/semver_bump.py --bump [patch|minor|major] --reason "<concise summary of changes>"
```

### Advanced Execution Flags (Use When Needed)
- **Reclassify Current Cycle (Prevent Double-Bumping):**
  ```bash
  python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reclassify --reason "<updated scope>"
  ```
- **Pre-Release / Release Candidate:**
  ```bash
  python3 skills/semver-governor/scripts/semver_bump.py --bump minor --prerelease beta --reason "<preview feature>"
  ```
- **Finalize Pre-Release to Clean Production:**
  ```bash
  python3 skills/semver-governor/scripts/semver_bump.py --finalize --reason "Graduate to stable production release"
  ```
- **Rollback Active Bump:**
  ```bash
  python3 skills/semver-governor/scripts/semver_bump.py --rollback
  ```
- **Bootstrap Missing Manifest (`package.json` at `1.0.0`):**
  Pass `--init-manifest` if the repository does not yet have a version manifest.

---

## Stage 4: Pipeline Hand-off (`version-sync` & `git-push-governor`)
1. `semver_bump.py` automatically updates all primary manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`, `version.txt`, `VERSION`) and auto-invokes `skills/version-sync/scripts/sync_version.py --sync` if present in the workspace.
2. Report the JSON verdict (`previous_version` -> `new_version` and `suggested_commit_message`) concisely to the user and hand off to `git-push-governor` when ready to synchronize changelogs and push.
