# Sincronizador Universal de Versiones (`version-sync`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-automatizacion-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Sincronizador universal de versiones políglota y auditor de *drift* (`v2.1.0`) conectado a `.agent/semver-ledger.json` (`pyproject.toml`, `Cargo.toml`, `pubspec.yaml`, `composer.json`, `version.txt`), protegiendo changelogs y lockfiles.

---

## Resumen

`version-sync` garantiza coherencia total del número de versión entre archivos planos (`version.txt`, `VERSION`), manifiestos políglotas (`package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`), componentes de interfaz, constantes en código fuente y badges de README, excluyendo automáticamente changelogs históricos y archivos lock.

---

## Capacidades Clave

- **Resolución Dual con el Ledger SemVer:** Lee tanto `base_version` como `new_version` desde `.agent/semver-ledger.json` (o acepta banderas explícitas `--from-version` / `--to-version`).
- **Descubrimiento Agnóstico (`--discover`):** Inventaría ubicaciones de versión en [`assets/version-manifest.json`](assets/version-manifest.json) entre manifiestos, constantes y badges.
- **Escudo de Archivos Protegidos:** Excluye automáticamente `CHANGELOG*.md`, `changelog*.md`, lockfiles y binarios; protege `skills/` salvo al pasar `--include-skills`.
- **Auditoría de Drift y Rollback Atómico (`--verify`, `--rollback`):** Confirma paridad exacta (`status: "clean"`) o revierte cambios de versión limpiamente.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
version-sync/
├── SKILL.md                      # Contrato canónico YAML y política de escudo
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── sync_version.py           # Motor de descubrimiento, propagación, auditoría y rollback
├── assets/
│   └── version-manifest.json     # Manifiesto de rutas de versión rastreadas
└── references/
    └── REFERENCE.md              # Referencia técnica y reglas de exclusión
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/version-sync/scripts/check_update.py

# 1. Descubrir ubicaciones con versión rastreables en el repositorio
python3 skills/version-sync/scripts/sync_version.py --discover

# 2. Propagar la nueva versión desde .agent/semver-ledger.json
python3 skills/version-sync/scripts/sync_version.py --sync

# 3. Auditar cero desviaciones (drift) de versión en archivos rastreados
python3 skills/version-sync/scripts/sync_version.py --verify

# 4. Revertir sincronizaciones a base_version si es necesario
python3 skills/version-sync/scripts/sync_version.py --rollback
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill version-sync --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
