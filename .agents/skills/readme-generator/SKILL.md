---
name: readme-generator
description: Generates or updates a production-grade root README.md (and bilingual mirrors) resolving author, brand, and license dynamically from .agent/project-blueprint.json, LICENSE, or polyglot manifests instead of hardcoding Sentinel Mexico. Uses Shields.io for-the-badge, Mermaid architecture, and setup guides; activates on empty READMEs, user requests, or 5 changelog entries (excluding version bumps).
license: MIT
compatibility: Universal (Python 3.10+, Git CLI — Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf)
metadata:
  author: "Sentinel Mexico"
  version: "2.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/readme-generator"
  category: documentation-and-governance
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Universal Polyglot README Generator (v2.1.0) Protocol

Produce and maintain institutional, token-optimized `README.md` documentation adhering to Sentinel Mexico standards (*ChronosID-Desktop* & *WhatsNexus-Desktop* layout) without reading the entire repository into the LLM context window.

---

## Activation Trigger Conditions & Strict Exclusion Gate

### Allowed Activation Triggers:
1. **Empty or Newly Scaffolded README:** `README.md` / `readme.md` does not exist, has `0 bytes`, or contains $\le 3$ placeholder lines (`reason == "empty_readme"`).
2. **5-Change Cadence Milestone:** At least 5 new version blocks (`## [X.Y.Z]`) have accumulated across `changelog.md` and `changelog-dev.md` since the last README sync (`unreflected_changes >= 5`).
3. **Explicit User Request:** The user explicitly asks to generate, translate, or update the README (invoke `--inspect --force`, which updates the README and resets the counter to `0`).

### Strict Exclusion Gate (Anti-Collision with `version-sync`):
- **NEVER TRIGGER FOR VERSION BUMPS:** If the only change in the repository is a version increment or version badge update, `readme_engine.py --inspect` returns `"can_generate": false, "reason": "version_bump_only_delegated_to_version_sync"`. Abort immediately and let `version-sync` handle inline version propagation.

---

## Stage 0: Version Freshness Gate (Self-Update Check)
Verify if a newer version of `readme-generator` exists in the official Sentinel Mexico cluster (cached for 24 hours):

```bash
python3 skills/readme-generator/scripts/check_update.py
```
*(Adjust the script path if installed inside `.agent/skills/` or `.agents/skills/`).*
- If `"update_available": true`, pause and ask the user:
  *"⚠️ Se detectó una nueva versión de la skill `readme-generator` (v`<latest>` disponible, instalada v`<current>`). ¿Deseas actualizarla antes de continuar? [S/N]"*

---

## Stage 1: Deterministic Metadata, Stack & Cadence Extraction
Run the deterministic extractor without loading raw source files into context:

```bash
# Automatic trigger inspection:
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# Or if the user explicitly requested updating the README before reaching 5 changes:
python3 skills/readme-generator/scripts/readme_engine.py --inspect --force
```

If `"can_generate": false`, stop immediately. If `"can_generate": true`, consume the JSON output (`metadata`, `badges`, `env_vars`, `media_assets`, `detected_locales`, `skills_catalog`, `tree`, and `readme_state.preserved_custom_blocks`).

---

## Stage 2: Interactive Language & Optional Modules Gate (Single-Turn Batch Prompt)
**MANDATORY STEP BEFORE WRITING:** Before generating or rewriting `README.md`, present a single, unified batch prompt asking the user for the **Target Language** and the **3 Optional Deep-Dive Modules**:

**📝 Configuración e Idioma para `README.md` (`<metadata.name>` v`<metadata.version>`):**
Antes de redactar la documentación oficial, confirma el idioma y los módulos opcionales que deseas incluir:

1. **Idioma de Redacción (Obligatorio):**
   - `[ES]` **Español** *(Redacta `README.md` íntegramente en español)*
   - `[EN]` **Inglés** *(Redacta `README.md` en inglés — estándar Open Source internacional)*
   - `[BI]` **Bilingüe Espejo** *(Crea `README.md` en inglés + `README.es.md` en español conectados con una barra superior de cambio de idioma)*
2. **Módulos Opcionales de Profundización:**
   - `[M1]` **Tabla Comparativa:** ¿Incluir comparativa técnica frente a otras alternativas? *(Si es Sí, indica los repositorios o programas contra los cuales comparar)*. ➡️ *Recomendado: No (salvo software con competidores directos)*
   - `[M2]` **Arquitectura y Seguridad:** ¿Incluir diagrama de flujo en Mermaid (` ```mermaid `), capas del sistema y modelo de seguridad? ➡️ *Recomendado: Sí*
   - `[M3]` **Estructura del Repositorio:** ¿Incluir el árbol jerárquico sanitizado del proyecto? ➡️ *Recomendado: Sí*

*Responde en una sola línea (ejemplo: `"Idioma: ES, Módulos: M2, M3"` o `"Idioma: BI, Módulos: M1 (comparar con X e Y), M2, M3"`).*

Wait for the user's response before assembling the file.

---

## Stage 3: Canonical Markdown Assembly Standard

Write `README.md` (and `README.es.md` / `README.en.md` if `[BI]` was selected) in the chosen language strictly adhering to this 11-section Sentinel Mexico architecture:

1. **# [REPOSITORY NAME]**
   - If media logos exist in `media_assets.logos`, embed the primary banner/logo cleanly above or below the title.
   - If `[BI]` (Bilingual) was selected, insert the language switcher bar right below the badges:
     `> 🌐 **Language / Idioma:** [English](README.md) | [Español](README.es.md)`
2. **Badges Bar (`style=for-the-badge`):**
   - Render the exact Shields.io badges returned in the `badges` JSON array (Version, Standard/Framework, Engine/Runtime, UI Design, License).
3. **Project Description (Descripción del Proyecto):**
   - A high-impact 2–3 sentence elevator pitch defining the repository's core purpose and target ecosystem.
4. **Overview (Descripción General):**
   - Detailed narrative explaining the operational problem solved, how the system works, and its value proposition.
5. **Key Features (Características Principales):**
   - Bulleted list highlighting primary capabilities (and a table of installed skills/tools if `skills_catalog` is non-empty).
6. **Optional Deep-Dive Modules (Included ONLY as selected in Stage 2):**
   - **[M1] Comparative Analysis Table (Tabla Comparativa):** Feature/performance/security matrix benchmarking the repository against the user-specified alternatives.
   - **[M2] Architecture & Security (Arquitectura y Seguridad):** Include a native ` ```mermaid ` architecture diagram reflecting the actual project layers, plus security invariants, sandboxing, and data-handling rules.
   - **[M3] Repository Structure (Estructura del Repositorio):** Insert the clean ASCII directory tree returned in `tree` (depth $\le 2$).
7. **Installation & Setup / Getting Started (Instalación y Configuración):**
   - Prerequisites, package manager commands (`pnpm`, `npm`, `uv`, `cargo`), step-by-step installation, execution scripts from `metadata.scripts`, and an Environment Variables table generated from `env_vars` (if `.env.example` exists).
8. **Tech Stack (Stack Tecnológico):**
   - Categorized Markdown table of languages, runtimes, frameworks, databases, and governance tools.
9. **Documentation (Documentación):**
   - Links to internal guides, `/locale/` dictionaries (`detected_locales`), and active changelogs (`changelog.md` and `changelog-dev.md`).
10. **Contributing (Contribución):**
    - Branch workflow (`dev` $\rightarrow$ `main`), Semantic Versioning rules (`semver-governor`), and Pull Request standards.
11. **License (Licencia):**
    - Official license declaration (`metadata.license`) linking to `[LICENSE](LICENSE)` and attribution to **Sentinel Mexico**.

### Custom Block Preservation Rule
If `readme_state.preserved_custom_blocks` is non-empty, re-insert every `<!-- SENTINEL:CUSTOM:START --> ... <!-- SENTINEL:CUSTOM:END -->` block intact in its corresponding position.

---

## Stage 4: Verification & Cadence Counter Reset (Mandatory Closeout)
Immediately after writing `README.md` (and any bilingual mirror), run the deterministic verifier and reset the 5-change cadence counter to `0`:

```bash
# 1. Verify zero broken local links and zero unresolved placeholders
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md

# 2. Reset the changelog delta counter to 0 and persist language/module preferences
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter --lang <es|en|bi> --modules <selected_modules>
```

If `--verify` reports any broken relative link (e.g., linking to a file that does not exist yet), fix the link immediately before concluding.
