---
name: i18n-governor
description: Universal internationalization (i18n) and localization governor (v2.1.0) for user-selected projects. Supports any canonical base locale (--source-locale <code> or .agent/project-blueprint.json), honors user custom_brand_terms without flagging them as hardcoded/untranslated, maintains an official 51-language catalog + BCP-47 tags inside standardized /locale/ directories, and enforces zero-hardcoding parity.
license: MIT
compatibility: Universal (Python 3.10+, Git CLI — Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf)
metadata:
  author: "Sentinel Mexico"
  version: "2.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/i18n-governor"
  category: internationalization-and-localization
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Universal Internationalization (i18n) & Localization Governor (v2.1.0)

Enforce a strict **Zero-Hardcoding Policy**, standardize all translation dictionaries inside **`/locale/`**, and guarantee **100% key parity and authentic translations** across every user-selected language from the 51-language catalog with minimal token consumption.

---

## Governing Invariants (Non-Negotiable Rules)
1. **User-Defined Primary Ground Truth:** The user selects the project's primary reference language (e.g., `es` $\rightarrow$ `/locale/es.json`, or `en` $\rightarrow$ `/locale/en.json`). That file is the authoritative schema blueprint for all translations.
2. **Strict `/locale/` Directory Standard:** Every translation file MUST reside inside `/locale/` (at root `/locale/` for single-environment repos, or `<workspace>/locale/` such as `frontend/locale/`, `backend/locale/`, `api/locale/` in monorepos). Legacy folders (`locales/`, `i18n/`, `messages/`, `lang/`) are automatically migrated into `/locale/`.
3. **Domain Context Isolation (Workspace Lock):** Never mix keys between workspaces (`frontend`, `backend`, `api`). Each workspace maintains its own isolated `/locale/` dictionary tree.
4. **Zero-Hardcoding Policy:** No user-facing text, button label, modal message, placeholder, tooltip, toast, or error notice may be burned ("quemado") directly in source code. All strings must resolve via key lookups against `/locale/<lang>.json`.
5. **100% Completion Across ALL Selected Languages:** Every target language chosen by the user from the 51-language catalog MUST be created and translated completely (`100%` key parity). Leaving untranslated copies of the primary language or omitting a selected language fails validation (`exit code 1`).

---

## Stage 0: Version Freshness Gate (Self-Update Check)
Verify if a newer version of `i18n-governor` exists in the official Sentinel Mexico cluster (cached for 24 hours):

```bash
python3 skills/i18n-governor/scripts/check_update.py
```
*(Adjust the script path if installed inside `.agent/skills/` or `.agents/skills/`).*
- If `"update_available": true`, pause and ask the user:
  *"⚠️ Se detectó una nueva versión de la skill `i18n-governor` (v`<latest>` disponible, instalada v`<current>`). ¿Deseas actualizarla antes de continuar? [S/N]"*

---

## Stage 1: Configuration & Interactive Language Selection Gate
First, run the audit command to check if `.agent/i18n-config.json` already exists:

```bash
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

### If `"status": "configuration_required"` (or if the user asks to change languages):
You **MUST** pause and ask the user in a single interactive batch prompt to choose their **Primary Reference Language** and their **Target Languages from the 51-Language Catalog**:

**🌐 Configuración de Internacionalización (`i18n-governor` v2.0.0):**
Antes de auditar o generar traducciones en `/locale/`, confirma los siguientes 2 parámetros:

1. **Idioma Principal de Referencia (Ground Truth):**
   ¿Cuál será el idioma maestro del proyecto cuyo archivo `.json` en `/locale/` servirá como referencia para todas las demás traducciones?
   ➡️ *Opciones comunes:* `es` (`es.json` - Español), `en` (`en.json` - Inglés), `pt` (`pt.json` - Portugués), o cualquiera de los 51 idiomas.
2. **Idiomas Destino a Traducir (Catálogo de 51 Idiomas):**
   ¿A cuáles de los **51 idiomas disponibles** deseas traducir el proyecto?
   - **América y Europa Occidental (12):** `es` (Español), `en` (Inglés), `pt` (Portugués), `fr` (Francés), `de` (Alemán), `it` (Italiano), `nl` (Neerlandés), `ca` (Catalán), `eu` (Euskera), `gl` (Gallego), `sv` (Sueco), `no` (Noruego), `da` (Danés), `fi` (Finés)
   - **Europa Central, Oriental y Nórdica (14):** `pl` (Polaco), `cs` (Checo), `sk` (Eslovaco), `hu` (Húngaro), `ro` (Rumano), `el` (Griego), `ru` (Ruso), `uk` (Ucraniano), `bg` (Búlgaro), `hr` (Croata), `sl` (Esloveno), `sr` (Serbio), `et` (Estonio), `lv` (Letón), `lt` (Lituano)
   - **Asia Oriental y Sudeste Asiático (9):** `zh-CN` (Chino Simplificado), `zh-TW` (Chino Tradicional), `ja` (Japonés), `ko` (Coreano), `vi` (Vietnamita), `th` (Tailandés), `id` (Indonesio), `ms` (Malayo), `tl` (Filipino)
   - **Medio Oriente, Sur de Asia y África (14):** `ar` (Árabe), `he` (Hebreo), `tr` (Turco), `fa` (Persa), `ur` (Urdu), `hi` (Hindi), `bn` (Bengalí), `ta` (Tamil), `te` (Telugu), `mr` (Maratí), `gu` (Guyaratí), `pa` (Panyabí), `sw` (Suajili)
   - **Atajos rápidos:** Escribe los códigos separados por coma (ej. `en, pt, fr, de, ja`) o escribe **`ALL`** para traducir a los 51 idiomas.

*Responde en una sola línea (ejemplo: `"Principal: es | Traducir a: en, pt, fr, de, it, ja"`).*

Once the user responds, persist the configuration, normalize all folders to `/locale/`, and bootstrap every selected target `.json` file:

```bash
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary <primary_code> --targets "<code1,code2,...>"
```

---

## Stage 2: Zero-Hardcoding Scan & `/locale/` Normalization
Ensure no legacy translation directories exist outside `/locale/` and scan the codebase for hardcoded user-facing strings:

```bash
# 1. Consolidate any stray locales/ or i18n/ folders into canonical /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 2. Scan source code (.tsx, .jsx, .vue, .svelte, .html, .py, .ts, .js) for burned-in strings
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded
```

If `--scan-hardcoded` detects hardcoded strings (`"status": "hardcoded_strings_detected"`):
1. Extract each hardcoded text into the primary reference dictionary (`/locale/<primary>.json`) under its `suggested_key` (or a clean domain key).
2. Replace the hardcoded string in the source file with the project's translation lookup function (`t('...')`, `$t('...')`, etc.).
3. Re-run `--scan-hardcoded` until `"status": "clean"`.

---

## Stage 3: Guaranteed Differential Translation for ALL Selected Languages
Run `--audit` to inspect the `discrepancies` across all configured workspaces and target languages. For **every** target language where `completion_pct < 100.0`:

1. **Extract the Token-Optimized Diff:**
   ```bash
   python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env <workspace_domain> --target <lang_code>
   ```
   This returns ONLY the keys that are missing, empty, copied without translation from the primary language, or have broken dynamic placeholders.

2. **Translate & Inject Deterministically:**
   - Translate every key in `source_keys` from `primary_language` into authentic, natural `target_language` prose.
   - **Strictly preserve** all dynamic variables (`{name}`, `{{count}}`, `%s`, `${var}`).
   - **Never copy** the primary language text as a fallback (except universal acronyms/brands in the whitelist: `HTTP`, `API`, `JSON`, `GitHub`, `Docker`, etc.).
   - Inject the translated patch into `/locale/<lang_code>.json`:
   ```bash
   python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '<JSON_PATCH>' --env <workspace_domain> --target <lang_code>
   ```

Repeat this loop for **every** target language in `configured_target_languages`. You are strictly forbidden from skipping any selected language.

---

## Stage 4: Mandatory 100% Verification Gate
After applying patches for all selected languages, run the final verification gate including the hardcoded string check:

```bash
python3 skills/i18n-governor/scripts/i18n_manager.py --audit --check-hardcoded
```

- The task is complete **ONLY** when the command returns `"status": "synced"` with exit code `0` (100% completion across all selected languages, all files inside `/locale/`, and 0 hardcoded strings).
