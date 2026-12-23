# Gobernador de Verificación Runtime (`vibe-verify-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-calidad-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Compuerta determinista de verificación runtime (`shell=False` + entorno sanitizado), cortafuegos anti-slop, disciplina estricta `ub-mode` (`CRAP < 10`, edición mínima, fuerza de aserciones, `--mutate-check`), TDD políglota (Python, TS/JS, Go, Rust), Smoke Build raíz, E2E flexible (Playwright, Cypress, `--e2e-cmd`) y *circuit breaker* (`v1.4.0`).

---

## Resumen

`vibe-verify-governor` cierra la brecha entre las *Domain Skills* y `semver-governor`. Antes de aceptar un entregable o release, crea snapshots sombra (`--snapshot`), escanea truncamientos, conflictos y secretos (`--audit-slop`), audita complejidad de McCabe ($CC \le 10$), índice CRAP < 10, anidamiento, código muerto y bloques duplicados DRY (`--audit-clean`), compila archivos modificados y dependientes (`--verify`), ejecuta pruebas con timeout (`--test-cmd`) y abre un *circuit breaker* ante bucles repetitivos.

---

## Capacidades Clave

- **Snapshots Sombra Pre-Flight (`--snapshot`):** Registra checkpoints inmutables vía `git stash create` en `.agent/verify-ledger.json` sin ensuciar el historial de ramas.
- **Cortafuegos Anti-Slop y Seguridad (`--audit-slop`):** Bloquea comentarios truncados con elipsis, stubs inconclusos, marcadores de conflicto, `debugger`/`breakpoint()`, imports rotos y credenciales de alta entropía ($H \ge 3.65$).
- **Auditoría Clean Code, Complejidad y CRAP < 10 (`--audit-clean`):** Calcula complejidad ciclomática AST/léxica, índice CRAP cruzando pruebas, profundidad de anidamiento (`> 4`), longitud (`> 65`), aridad (`> 6`), código inalcanzable y clones DRY de 8 líneas.
- **Compilación Políglota y Radio de Impacto (`--verify`):** Cruza dependientes `in<-` en `.agent/topology-index.json` y verifica sintaxis/tipos en Python (`ast` + `py_compile`), JSON (`json.loads`), Bash (`bash -n`), JS (`node --check`), TypeScript (`tsc --noEmit`) y Rust (`cargo check`).
- **Compuerta Estricta `ub-mode` y Pruebas de Mutación (`--ub-gate`, `--audit-minimal-edit`, `--audit-assertions`, `--mutate-check`):** Bloquea reescrituras masivas (`>65%`), exige `CRAP < 10`, cero clones DRY, aserciones reales anti-tautologías y ejecuta mutación ligera restaurando bytes exactos.
- **Ciclo TDD y Scaffolding de Pruebas (`--audit-tdd`, `--scaffold-test`):** Audita el emparejamiento de archivos de prueba unitaria (`test_*.py`, `*.test.ts`) y genera esqueletos `unittest`/`vitest` deterministas para símbolos públicos.
- **Root Smoke Build y Playwright E2E (`--smoke-build`, `--scaffold-e2e`, `--e2e`):** Ejecuta `npx tsc --noEmit` + `npm run build` (o build nativo) desde `/` y pruebas Playwright E2E atrapando `console.error`, `pageerror` y HTTP `>= 500`, alimentando el *circuit breaker*.
- **Ejecutor Aislado con Timeout (`--test-cmd`, `--timeout`):** Filtra comandos destructivos, limpia secretos de entorno, aplica límite de tiempo y archiva logs crudos en `.agent/recovery-vault/`.
- **Circuit Breaker Anti-Espiral (`--rollback`, `--reset-circuit`):** Pasa a estado `OPEN` tras 2 huellas idénticas seguidas o 3 fallos consecutivos, obligando a restaurar snapshot o documentar causa raíz.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
vibe-verify-governor/
├── SKILL.md                      # Contrato canónico YAML y protocolo de verificación
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── verify_engine.py          # Motor de cortafuegos, compilación, sandbox y circuit breaker
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Especificación formal, máquina de estados y reglas de seguridad
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/vibe-verify-governor/scripts/check_update.py --soft

# 1. Crear snapshot sombra no destructivo previo a ediciones
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"

# 2. Ejecutar cortafuegos anti-slop y auditoría Clean Code CRAP < 10 / DRY
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-slop
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-clean

# 3. Verificación completa: ub-mode, TDD, Root Smoke Build, Clean Code y pruebas
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-tdd
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --smoke-build
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --audit-clean --test-cmd "bash ./scripts/validate-skills.sh"

# 4. Consultar ledger, revertir al último snapshot o reiniciar circuit breaker
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --status
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "Causa raíz resuelta"
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill vibe-verify-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
