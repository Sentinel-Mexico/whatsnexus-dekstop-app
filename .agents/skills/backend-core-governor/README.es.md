# Gobernador de Núcleo Backend (`backend-core-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador determinista y políglota del núcleo backend (+16 lenguajes), patrón seleccionable (`--arch-style`), paridad de `.env.example` y servicios de dominio (`v1.1.0`) con exportación de `.agent/backend-ledger.json`.

---

## Resumen

`backend-core-governor` protege el núcleo interno de aplicaciones backend durante sesiones de vibecoding. Antes de exponer capas de transporte externas (REST/GraphQL, MCP o CLI), exige paridad del 100% de variables de entorno contra `.env.example`, bloquea secretos en prefijos públicos de frontend, elimina mocks temporales en servicios productivos, valida migraciones SQL/ORM y resiliencia HTTP, y exporta un inventario `handshake_catalog` verificado.

---

## Capacidades Clave

- **Paridad de Entorno y Frontera Cliente/Servidor (`--audit-env`, `--sync-env-example`):** Extrae lecturas de variables en Python, JS/TS, Go, Rust, PHP y Shell, detecta claves faltantes, bloquea secretos bajo `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_`/`REACT_APP_` y sincroniza `.env.example` con valores seguros.
- **Higiene Anti-Mocks de Vibecoding (`--audit-mocks`):** Detecta arreglos `mock*`/`fake*`, comentarios inconclusos de base de datos y retardos simulados dentro de servicios productivos fuera de `/tests/`.
- **Seguridad de Capa de Datos y Migraciones (`--audit-data`):** Inventaría modelos Prisma, SQLAlchemy/Django/SQLModel, Drizzle y tablas SQL DDL, detectando `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` sin guardia y bloques `except: pass` / `catch {}` silenciosos.
- **Resiliencia de Servicios (`--audit`):** Analiza vía AST Python llamadas salientes (`requests`, `httpx`, `urlopen`) sin parámetro explícito `timeout=`.
- **Ledger de Handshake (`.agent/backend-ledger.json`):** Expone `env_contracts`, `data_models` y `domain_services` verificados para skills constructoras de API, MCP o CLI.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
backend-core-governor/
├── SKILL.md                      # Contrato canónico YAML y 5 invariantes
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── backend_engine.py         # Motor de paridad env, anti-mocks, datos y handshake
│   └── check_update.py           # Compuerta de verificación de versión (24 h)
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Separación arquitectónica, reglas y esquema handshake
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/backend-core-governor/scripts/check_update.py --soft

# 1. Ejecutar auditoría completa o delta y generar .agent/backend-ledger.json
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta

# 2. Auditorías focalizadas o sincronización segura de .env.example
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-env
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-mocks
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-data
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example

# 3. Consultar estado de la compuerta y conteos del handshake
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --status
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill backend-core-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
