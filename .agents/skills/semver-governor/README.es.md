# Gobernador Políglota SemVer (`semver-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador políglota de Versionado Semántico (**SemVer 2.0.0**) y ciclo de vida de releases (`v2.1.0`) con soporte nativo para `pyproject.toml`, `Cargo.toml`, `pubspec.yaml`, `composer.json`, `version.txt` y fallback al ledger sin exigir `package.json`.

---

## Resumen

`semver-governor` automatiza el cálculo e incremento de versión en `package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json` y `version.txt`. Analiza cambios reales (`--analyze-impact`), persiste cada ciclo en `.agent/semver-ledger.json` para evitar inflar versiones durante una misma tarea, soporta identificadores `alpha`/`beta`/`rc` con metadatos `+build` y coordina directamente a `version-sync` y `git-push-governor`.

---

## Capacidades Clave

- **Analizador Determinista de Impacto (`--analyze-impact`):** Sugiere incrementos `major`, `minor` o `patch` analizando cambios pendientes y en stage.
- **Ledger Anti-Inflación por Ciclo:** Registra `base_version` y `new_version` en `.agent/semver-ledger.json`, permitiendo reclasificar (`--reclassify`) o revertir (`--rollback`) antes del push.
- **Graduación de Hito `>= 1.0.0` (`--finalize`):** Promueve versiones preliminares o `0.x.x` a un lanzamiento estable `MAJOR.MINOR.PATCH`.
- **Soporte Políglota Multi-Manifiesto (`--init-manifest`, `--bump`):** Sincroniza versiones nativas en manifiestos de múltiples ecosistemas y `version.txt`.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
semver-governor/
├── SKILL.md                      # Contrato canónico YAML y reglas SemVer
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── semver_bump.py            # Motor políglota de impacto, bump y ledger
└── references/
    └── REFERENCE.md              # Especificación SemVer 2.0.0 y contrato del ledger
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/semver-governor/scripts/check_update.py

# 1. Consultar manifiestos actuales y estado del ledger SemVer
python3 skills/semver-governor/scripts/semver_bump.py --status

# 2. Analizar impacto heurístico en git diff
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact

# 3. Ejecutar incremento SemVer (patch | minor | major | prerelease)
python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reason "Nuevo módulo funcional"

# 4. Reclasificar o revertir el ciclo activo antes del push
python3 skills/semver-governor/scripts/semver_bump.py --reclassify --bump major --reason "Cambio incompatible"
python3 skills/semver-governor/scripts/semver_bump.py --rollback
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill semver-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
