# Gobernador de Git Push y Changelogs Duales (`git-push-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Orquestador interactivo de Git push y sincronizador *case-insensitive* de changelogs duales (`v2.1.0`) conectado nativamente con `semver-governor` (`.agent/semver-ledger.json`) y `version-sync`.

---

## Resumen

`git-push-governor` se activa únicamente al concluir una tarea (o ante solicitud explícita de publicación) para inspeccionar ramas locales/remotas (`--discover`), confirmar con el usuario el destino (`dev`, `main`, `both`, rama específica o `none`), actualizar de forma idempotente `changelog.md` y/o `changelog-dev.md` bajo Keep a Changelog, ejecutar hooks pre-push, crear el commit atómico, publicar al remoto y cerrar el ciclo SemVer activo.

---

## Capacidades Clave

- **Descubrimiento de Ramas y Ledger (`--discover`):** Reporta cambios pendientes, ramas disponibles, rama actual, remotos configurados y el estado de `.agent/semver-ledger.json`.
- **Sincronización Idempotente de Changelogs (`--sync-changelog`):** Actualiza `changelog.md` (`main`) y/o `changelog-dev.md` (`dev`) sin duplicar encabezados `## [version]`.
- **Hooks Pre-Push Automáticos (`--execute`):** Ejecuta `version-sync` e indexación de repositorio antes del commit atómico.
- **Publicación Segura Multi-Rama:** Soporta push individual (`dev` o `main`), sincronizado dual (`both`) o cancelación local (`none`).
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
git-push-governor/
├── SKILL.md                      # Contrato canónico YAML y compuerta de activación
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── push_governor.py          # Motor determinista de ramas, changelogs y push
└── references/
    └── REFERENCE.md              # Referencia técnica y reglas de changelog
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/git-push-governor/scripts/check_update.py

# 1. Descubrir ramas, cambios pendientes y estado del ledger SemVer
python3 skills/git-push-governor/scripts/push_governor.py --discover

# 2. Actualizar changelogs localmente sin hacer commit ni push
python3 skills/git-push-governor/scripts/push_governor.py --sync-changelog main

# 3. Ejecutar sincronización de changelog, hooks, commit atómico y push
python3 skills/git-push-governor/scripts/push_governor.py --execute main
python3 skills/git-push-governor/scripts/push_governor.py --execute both
python3 skills/git-push-governor/scripts/push_governor.py --execute none
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill git-push-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
