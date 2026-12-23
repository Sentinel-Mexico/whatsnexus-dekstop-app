---
name: git-push-governor
description: Interactive Git push orchestrator and dual-changelog synchronizer (v2.1.0). Connects with .agent/semver-ledger.json and polyglot manifests, discovers local/remote branches, prompts the user for push destination strictly at task completion, idempotently updates CHANGELOG.md / changelog.md and CHANGELOG-dev.md / changelog-dev.md (case-insensitive to prevent duplicates), runs pre-push hooks, and commits/pushes atomically.
license: MIT
compatibility: Universal (Python 3.10+, Git CLI — Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf)
metadata:
  author: "Sentinel Mexico"
  version: "2.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/git-push-governor"
  category: release-and-version-governance
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Git Push & Dual-Changelog Governor (v2.1.0) Protocol

Coordinate repository pushes, synchronize dual changelog documentation (`changelog.md` and `changelog-dev.md`), and execute atomic release commits at the conclusion of a task without context overflow.

---

## Activation Trigger Criteria (Strict Precondition Gate)
Invoke this skill **ONLY** when:
1. The user's primary task, prompt, or technical objective has been **completely resolved** (or the user explicitly requests a push/release).
2. `semver-governor` has already evaluated and bumped the version for the current task cycle.
3. Uncommitted modifications, unpushed commits, or an active SemVer ledger cycle exist in the repository.

**NEVER** trigger this workflow during intermediate file edits, mid-task debugging, or internal reasoning steps.

---

## Stage 0: Version Freshness Gate (Self-Update Check)
Verify if a newer version of `git-push-governor` is available in the official Sentinel Mexico cluster (cached for 24 hours):

```bash
python3 skills/git-push-governor/scripts/check_update.py
```
*(Adjust the script path if installed inside `.agent/skills/` or `.agents/skills/`).*
- If `"update_available": true`, pause and ask the user:
  *"⚠️ Se detectó una nueva versión de la skill `git-push-governor` (v`<latest>` disponible, instalada v`<current>`). ¿Deseas actualizarla antes de continuar? [S/N]"*

---

## Stage 1: Deterministic Branch, Delta & Ledger Discovery
Inspect the repository state, available branches, and `.agent/semver-ledger.json` deterministically:

```bash
python3 skills/git-push-governor/scripts/push_governor.py --discover
```

The script returns a JSON summary including:
- `ready_for_push`: boolean
- `current_version`: active SemVer string (from `semver-ledger.json` or polyglot manifest)
- `semver_active_cycle`: object containing `reason`, `level`, and `suggested_commit_message` from `semver-governor`
- `branches`: list of local branches
- `current_branch`: active branch

If `"ready_for_push": false`, skip this skill and conclude normally.

---

## Stage 2: Target Selection Prompt (Single-Turn Batch Format)
When `ready_for_push` is `true`, prompt the user once listing all discovered branches plus the fixed options **`[A] Todos`** and **`[N] Ninguno`**:

**📦 Conclusión de Tarea — Sincronización de Changelog y Push (`v<current_version>`):**
Se han detectado cambios listos para publicar. Selecciona la rama de destino para el push:
- `[1]` `dev` *(Actualiza `changelog-dev.md` y hace push a `origin/dev`)*
- `[2]` `main` *(Actualiza `changelog.md` y hace push a `origin/main`)*
- `[...]` *(Cualquier otra rama detectada en `branches`)*
- `[A]` **Todos** *(Sincroniza `changelog-dev.md` y `changelog.md` a la par, y hace push atómico a `dev` y `main`)*
- `[N]` **Ninguno** *(Cancela el push a la red y conserva los cambios localmente)*

*¿A cuál rama deseas realizar el push?*

Wait for the user's explicit selection before executing Stage 3.

---

## Stage 3: Atomic Changelog Sync, Commit & Push Execution
Based on the user's choice, run the deterministic pipeline with `--execute`. The script automatically reads the change summary and commit message from `.agent/semver-ledger.json` (you may override `--reason` only if no ledger entry exists):

1. **Si elige `dev`:**
   ```bash
   python3 skills/git-push-governor/scripts/push_governor.py --execute dev
   ```
   - Actualiza de forma idempotente `changelog-dev.md`.
   - Ejecuta `version-sync` y `repo-graph-index` (si existen en el proyecto).
   - Crea el commit de versión con todos los cambios y ejecuta `git push -u origin dev`.

2. **Si elige `main`:**
   ```bash
   python3 skills/git-push-governor/scripts/push_governor.py --execute main
   ```
   - Actualiza de forma idempotente `changelog.md` bajo el estándar Keep a Changelog.
   - Ejecuta hooks pre-push, crea el commit atómico y ejecuta `git push -u origin main`.

3. **Si elige `Todos` (`all` / `both`):**
   ```bash
   python3 skills/git-push-governor/scripts/push_governor.py --execute both
   ```
   - Actualiza simultáneamente `changelog-dev.md` y `changelog.md`.
   - Ejecuta hooks pre-push, crea el commit atómico, sincroniza `dev` y `main` verificando que no existan conflictos y ejecuta `git push` a ambas ramas remotas.

4. **Si elige otra rama específica (`<branch>`):**
   ```bash
   python3 skills/git-push-governor/scripts/push_governor.py --execute <branch>
   ```

5. **Si elige `Ninguno` (`none`):**
   ```bash
   python3 skills/git-push-governor/scripts/push_governor.py --execute none
   ```
   - Cancela la operación de red y confirma al usuario que los archivos permanecen en el entorno local.

*(Nota: Si solo deseas actualizar los archivos de changelog en disco sin hacer commit ni push, utiliza `--sync-changelog [dev|main|both]` en lugar de `--execute`).*
