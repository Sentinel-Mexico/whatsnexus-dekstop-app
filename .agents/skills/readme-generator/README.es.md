# Generador Políglota de README (`readme-generator`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-documentacion-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Generador políglota de `README.md` de nivel empresarial que resuelve marca, autor y licencia dinámicamente desde `.agent/project-blueprint.json`, `LICENSE` y manifiestos nativos (`v2.1.0`).

---

## Resumen

`readme-generator` extrae telemetría real del repositorio —manifiestos, `.agent/semver-ledger.json`, catálogo `skills/`, diccionarios `/locale/`, variables `.env.example` y recursos visuales— mientras solicita en una sola interacción el idioma destino (`Inglés`, `Español` o `Bilingüe Espejo`) y 3 módulos opcionales, preservando bloques `SENTINEL:CUSTOM`, respetando la cadencia de 5 cambios y auditando enlaces rotos.

---

## Capacidades Clave

- **Selector en Lote de Idioma y Módulos (`--inspect`):** Permite elegir entre `Inglés`, `Español` o `Bilingüe Espejo` más 3 módulos opcionales (Tabla Comparativa, Arquitectura y Seguridad con Mermaid, Estructura del Repositorio).
- **Aislamiento ante Bumps de Versión:** Devuelve `reason: "version_bump_only"` cuando el único cambio es de versión, delegando estrictamente en `version-sync`.
- **Cadencia cada 5 Cambios (`--reset-counter`):** Controla el umbral acumulado en `changelog.md` / `changelog-dev.md` usando [`assets/readme-state.json`](assets/readme-state.json).
- **Preservación de Bloques Personalizados:** Protege secciones humanas entre `<!-- SENTINEL:CUSTOM:START -->` y `<!-- SENTINEL:CUSTOM:END -->`.
- **Auditor Post-Escritura (`--verify`):** Valida enlaces relativos locales y bloquea placeholders o marcadores sin resolver.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
readme-generator/
├── SKILL.md                      # Contrato canónico YAML y protocolo en lote
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── readme_engine.py          # Extractor políglota, cadencia y verificador de enlaces
├── assets/
│   └── readme-state.json         # Estado del contador de cadencia de changelogs
└── references/
    └── REFERENCE.md              # Blueprint de secciones, catálogo de badges y reglas
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/readme-generator/scripts/check_update.py

# 1. Inspeccionar telemetría del repositorio, cadencia y razón de activación
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# 2. Auditar enlaces rotos y placeholders en README.md y su espejo
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.es.md

# 3. Reiniciar contador de cadencia tras actualizar la documentación
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill readme-generator --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
