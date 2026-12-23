# Gobernador de Contratos y Bloqueo de Specs (`spec-lock-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador determinista de congelamiento de funcionalidades, invariantes de contrato AST/políglota, Registro de Decisiones Arquitectónicas (ADRs) y compilador de continuidad entre sesiones (`v1.1.0`) contra amnesia de sesión y regresiones durante vibecoding.

---

## Resumen

`spec-lock-governor` congela módulos aprobados y decisiones arquitectónicas dentro de `.agent/spec-locks.json`. Con bloqueos `interface`, permite refactors internos sin romper firmas, rutas HTTP, flags CLI o aserciones regex. Mediante `--record-adr` y `--compile-handoff`, persiste ADRs (`ACCEPTED` | `SUPERSEDED`) expuestos automáticamente en `--pre-flight` y genera `.agent/CONTEXT_HANDOFF.md` (<250 tokens) para continuidad instantánea entre runtimes de IA.

---

## Capacidades Clave

- **Congelamiento de Contratos (`--lock --mode interface|strict`):** Extrae firmas AST públicas (Python, TS/JS, Go, Rust, Shell), claves JSON, endpoints HTTP y flags CLI o hashes SHA-256.
- **Registros de Decisiones Arquitectónicas (`--record-adr`, `--list-adrs`, `--supersede-adr`):** Persiste `ADR-NNN` en `.agent/spec-locks.json` e inyecta automáticamente ADRs `ACCEPTED` durante `--pre-flight`.
- **Compilador de Handoff entre Sesiones (`--compile-handoff`):** Resume estado Git, ADRs, locks y compuertas `.agent/*.json` en `.agent/CONTEXT_HANDOFF.md` (<250 tokens).
- **Invariantes Regex (`--must-contain`, `--must-not-contain`) y Escudo del Plano de Control (`--shield-control-plane`):** Protege patrones críticos y archivos como `AGENTS.md`, `CLAUDE.md` y `catalog.schema.json`.
- **Pre-Flight y Verificación (`--pre-flight`, `--verify`):** Consulta dependientes a 1 salto en `.agent/topology-index.json` y bloquea regresiones antes de liberar cambios.
- **Evolución con Aprobación Humana (`--refresh-lock`, `--unlock`) y Compuerta de 24 h (`scripts/check_update.py`).**

---

## Estructura de Archivos

```text
spec-lock-governor/
├── SKILL.md                      # Contrato canónico YAML y reglas de desbloqueo
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── spec_lock_engine.py       # Motor de congelamiento, verificación AST y escudo
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Aritmética de compatibilidad de firmas y códigos de error
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/spec-lock-governor/scripts/check_update.py --soft

# 1. Activar escudo del plano de control y congelar contratos de una funcionalidad
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --shield-control-plane
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . \
  --lock --feature "core-engine" --mode interface --files src/service.py --must-contain "@require_auth"

# 2. Inspeccionar restricciones activas antes de editar un archivo
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --pre-flight src/service.py

# 3. Verificar cumplimiento contra bloqueos activos y consultar estado
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --verify
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --status

# 4. Actualizar o liberar un bloqueo solo tras aprobación explícita del usuario
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --refresh-lock "core-engine" --reason "Cambio aprobado"
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill spec-lock-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
