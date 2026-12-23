# Universal README Generator (v2.0.0) — Technical Reference

## 1. Multilingual Section Heading Equivalence (`ES` / `EN`)

When generating the README in Spanish (`ES`), English (`EN`), or Bilingual Mirror mode (`BI`), use these canonical section headers:

| Section Order | English Header (`EN`) | Spanish Header (`ES`) | Condition |
| :--- | :--- | :--- | :--- |
| **1 & 2** | `# <Repo Name>` + Badges | `# <Repo Name>` + Badges | Mandatory |
| **3** | *(Lead Elevator Pitch Blockquote/Paragraph)* | *(Párrafo Ejecutivo de Presentación)* | Mandatory |
| **4** | `## Overview` | `## Descripción General` | Mandatory |
| **5** | `## Key Features` | `## Características Principales` | Mandatory |
| **6.1 (M1)** | `## Comparative Analysis` | `## Tabla Comparativa` | Optional (`[M1]`) |
| **6.2 (M2)** | `## Architecture & Security` | `## Arquitectura y Seguridad` | Optional (`[M2]`) |
| **6.3 (M3)** | `## Repository Structure` | `## Estructura del Repositorio` | Optional (`[M3]`) |
| **7** | `## Getting Started & Installation` | `## Instalación y Configuración` | Mandatory |
| **8** | `## Tech Stack` | `## Stack Tecnológico` | Mandatory |
| **9** | `## Documentation & Changelogs` | `## Documentación y Changelogs` | Mandatory |
| **10** | `## Contributing` | `## Contribución` | Mandatory |
| **11** | `## License` | `## Licencia` | Mandatory |

---

## 2. Custom Protected Blocks (`<!-- SENTINEL:CUSTOM -->`)
Users or agents can wrap custom hand-crafted Markdown sections inside `README.md` using HTML comment markers:

```markdown
<!-- SENTINEL:CUSTOM:START id="custom-benchmarks" -->
### Custom Benchmark Results
| Workload | Latency |
| :--- | :--- |
| Local | 4ms |
<!-- SENTINEL:CUSTOM:END -->
```

`readme_engine.py --inspect` automatically extracts all `SENTINEL:CUSTOM` blocks in `readme_state.preserved_custom_blocks` so they are never lost during 5-changelog cadence updates.

---

## 3. 5-Change Cadence & `version-sync` Boundary
- **State File:** `skills/readme-generator/assets/readme-state.json` stores `last_sync_entries`, `last_synced_version`, `preferred_language`, and `optional_modules`.
- **Cadence Formula:** `unreflected_changes = total_unique_changelog_versions - last_sync_entries`.
- **Auto-Activation:** Triggers when `unreflected_changes >= 5` or `README.md` is empty.
- **Manual Override (`--force`):** Triggers immediately upon explicit user request and resets `unreflected_changes` to `0` via `--reset-counter`.
- **Strict Boundary:** If `git status` shows only version manifest changes (`package.json`, `pyproject.toml`, `Cargo.toml`, `version.txt`, `VERSION`), `readme_engine.py` blocks execution and defers to `version-sync`.
