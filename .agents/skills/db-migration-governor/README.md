# DB Migration Governor (`db-migration-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic database schema diffing, zero-downtime DDL security firewall, and idempotent executable migration compiler (`v1.1.0`) across **12 SQL & NoSQL engines** with selectable `id_strategy`, `delete_policy`, and `tenancy_policy`.

---

## Overview

`db-migration-governor` eliminates silent schema drift, lock-heavy DDL mistakes, and missing migration scripts during vibecoding. It extracts tables across Prisma (`schema.prisma`), Drizzle (`pgTable`/`mysqlTable`/`sqliteTable`), Python ORMs (SQLAlchemy/SQLModel/Django), and raw `.sql` files into `.agent/db-schema-ledger.json`, audits 10 deterministic data-security & zero-downtime rules, and compiles complete `UP` + `ROLLBACK` SQL ready to embed directly in the agent's final response (`Clarity Override`).

---

## Key Capabilities

- **Polyglot Schema Discovery & O(Delta) Diff (`--audit`):** Parses Prisma, Drizzle, Python ORMs, and SQL DDL files without flooding the LLM context window.
- **Mandatory Executable SQL Delivery (`--compile-sql`):** Generates timestamped, idempotent, transactional `UP` and `DOWN` SQL scripts in `.agent/migrations/` plus structured `delivery_markdown`.
- **10-Rule Zero-Downtime & Data Security Firewall:** Blocks unapproved `DROP`/`TRUNCATE`, hardcoded DB connection URIs, raw SQL string interpolation (`CWE-89`), `ADD COLUMN ... NOT NULL` without `DEFAULT`, plaintext `password`/PII columns, missing primary keys, unbounded `DELETE`/`UPDATE` without `WHERE`, unindexed foreign keys, soft-delete/tenant filter gaps, and non-concurrent index creation.
- **Verified Query Registry (`--register-query`):** Stores parameterized SQL query templates in `.agent/db-schema-ledger.json` while rejecting interpolated queries.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
db-migration-governor/
├── SKILL.md                      # Canonical skill contract & mandatory SQL delivery rule
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── db_migration_engine.py    # Polyglot schema parser, 10-rule auditor & SQL compiler
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Expand-Backfill-Contract guide & 10-rule security matrix
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/db-migration-governor/scripts/check_update.py --soft

# 1. Discover ORM/SQL schemas, compute delta vs ledger, and run 10 security rules
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# 2. Compile idempotent UP + ROLLBACK SQL for detected changes
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"

# 3. Register a verified parameterized query & check ledger status
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --register-query --id "fetch_active_tenant_users" \
  --sql "SELECT id, email, role FROM users WHERE tenant_id = $1 AND deleted_at IS NULL LIMIT 50;"
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --status
```

---

## Installation

```bash
./scripts/install-skill.sh --skill db-migration-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
