# Backend Core Governor (`backend-core-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic polyglot backend core (16+ languages), selectable `--arch-style` (`hexagonal`, `clean`, `mvc`, `serverless`, `minimal-script`, etc.), environment-contract parity, and domain-service governor (`v1.1.0`) exporting `.agent/backend-ledger.json`.

---

## Overview

`backend-core-governor` hardens the internal core of backend systems during high-velocity vibecoding. Before external REST/GraphQL, MCP, or CLI protocol layers wrap business logic, it verifies 100% environment variable parity against `.env.example`, blocks server secrets under public frontend prefixes, eliminates temporary mock stubs in production services, checks SQL/ORM migrations and error resilience, and exports a verified `handshake_catalog`.

---

## Key Capabilities

- **Environment Contract Parity & Client Boundary (`--audit-env`, `--sync-env-example`):** Extracts env lookups across Python, JS/TS, Go, Rust, PHP, and Shell, flags missing declarations, blocks server secrets prefixed with `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_`/`REACT_APP_`, and generates safe `.env.example` placeholders.
- **Anti-Mock Drift Hygiene (`--audit-mocks`):** Flags hardcoded `mock*`/`fake*` collections, leftover DB stub comments, and simulated latency sleeps inside production services outside test directories.
- **Data Layer & Migration Safety (`--audit-data`):** Inventories Prisma, SQLAlchemy/Django/SQLModel, Drizzle, and SQL DDL entities while detecting unguarded `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` statements and silent `except: pass` / `catch {}` blocks.
- **Service Resilience (`--audit`):** Uses Python AST analysis to catch outbound HTTP calls (`requests`, `httpx`, `urlopen`) missing explicit `timeout=` bounds.
- **Downstream Handshake Ledger (`.agent/backend-ledger.json`):** Publishes verified `env_contracts`, `data_models`, and `domain_services` for API, MCP, and CLI builders.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
backend-core-governor/
├── SKILL.md                      # Canonical skill contract & 5 invariants
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── backend_engine.py         # Env parity, anti-mock, data-layer & handshake engine
│   └── check_update.py           # 24h cached update check gate
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Architecture separation, rule table & handshake schema
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/backend-core-governor/scripts/check_update.py --soft

# 1. Run full or delta backend core audit and export .agent/backend-ledger.json
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta

# 2. Run targeted audits or safely populate missing keys in .env.example
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-env
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-mocks
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-data
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example

# 3. Inspect backend gate status and handshake counts
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --status
```

---

## Installation

```bash
./scripts/install-skill.sh --skill backend-core-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
