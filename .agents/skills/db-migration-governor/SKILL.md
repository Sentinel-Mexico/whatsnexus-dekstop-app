---
name: db-migration-governor
description: Deterministic database schema auditor (SQL & NoSQL dialects via --dialect), selectable id/delete/tenancy schema policies reading .agent/project-blueprint.json, zero-downtime DDL safety firewall, and executable migration compiler. Detects ORM and schema diffs via .agent/db-schema-ledger.json and mandates delivering complete executable UP and ROLLBACK scripts directly in the final response.
license: MIT
compatibility: Claude Code, Antigravity, Cursor, Codex, Gemini CLI, GitHub Copilot, Windsurf (Python 3.10+, Git CLI)
metadata:
  author: Sentinel Mexico
  version: "1.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/db-migration-governor"
  category: arquitectura
allowed-tools: Bash(python3:*) Bash(git:*) Read Write
---

# Database & SQL Migration Governor (Zero-Downtime DDL & Executable SQL Delivery)

Govern all database schema changes, ORM model evolutions, data security boundaries, and SQL migrations with minimal token overhead. Whenever a task creates, modifies, or queries database tables, models, or migrations, activate this skill to enforce zero-downtime DDL safety and guarantee that the user receives the **complete, idempotent, executable SQL code** directly in your final response.

---

## Governing Invariants (Non-Negotiables)

1. **Mandatory Executable SQL Delivery in Final Response (`Clarity Override`):**
   - Whenever any database schema, table, column, index, constraint, seed, or migration is created or modified (even via an ORM like Prisma, Drizzle, TypeORM, or SQLAlchemy), you MUST output the **complete, ready-to-run SQL script (`UP` + `ROLLBACK / DOWN`)** inside a fenced ```` ```sql ```` block in your final response to the user.
   - **Never abbreviate or truncate SQL with comments** like `-- ... rest of columns` or `-- add remaining tables here`. Even when `token-economy-governor` is set to `telegraphic` or `atomic` profile, apply **Automatic Clarity Override** to the SQL block so the user can copy and execute it directly in their database console (pgAdmin, phpMyAdmin, DBeaver, Supabase, or CLI).
2. **Zero-Downtime & Destructive DDL Human Gate:**
   - Never execute or finalize destructive DDL (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`, or type-narrowing `ALTER COLUMN`) without presenting an impact warning and obtaining explicit user authorization.
   - Never add a `NOT NULL` column to an existing table without a safe `DEFAULT` value or a 3-step expand-backfill-contract migration.
3. **Data Security & Parameterization Firewall:**
   - All application queries must use parameterized placeholders (`$1`, `?`, `:param`). Dynamic string interpolation in SQL is strictly blocked (`CWE-89`).
   - Credentials and sensitive secrets must never be stored in plaintext columns (`password` -> use `password_hash`; API keys/PII -> use `encrypted_*`).
   - Database connection strings (`DATABASE_URL`) must reside exclusively in environment variables audited by `backend-core-governor`.
4. **Ledger-First Token Economy:**
   - Do not read entire migration histories or dump large schemas into context. Query `.agent/db-schema-ledger.json` via `db_migration_engine.py` to inspect table structures and delta diffs in <150 tokens.

---

## Stage 0: Version Freshness Gate (24-Hour Cache)

At session start, verify whether an updated version of `db-migration-governor` exists in the official Sentinel Mexico cluster:

```bash
python3 skills/db-migration-governor/scripts/check_update.py --soft
```
*(Adjust the script prefix if executing from `.agents/skills/` or `.agent/skills/`).*

---

## Stage 1: Schema Discovery, Delta Diff & Security Audit (`--audit`)

Before and after modifying any database model, ORM schema, or SQL file, run the deterministic database engine:

```bash
# Auto-detect dialect (or read database_profile.engine from .agent/project-blueprint.json)
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# Specify SQL/NoSQL engine and selectable schema policies explicitly
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit \
  --dialect postgresql --id-strategy uuid-v7 --delete-policy hard-delete --tenancy-policy single-tenant
```

- **Supported `--dialect` engines:** `postgresql`, `mysql`, `mariadb`, `sqlite`, `mssql`, `oracle`, `cockroachdb`, `mongodb`, `dynamodb`, `firestore`, `redis`, `custom`.
- **Selectable Schema Policies:**
  - `--id-strategy`: `uuid-v7 | uuid-v4 | ulid | cuid2 | bigint-auto | int-auto | custom`
  - `--delete-policy`: `soft-delete | hard-delete | hybrid` *(choosing `hard-delete` suppresses `deleted_at` filter warnings)*
  - `--tenancy-policy`: `single-tenant | multi-tenant-column | multi-tenant-rls | multi-tenant-schema` *(choosing `single-tenant` suppresses `tenant_id` filter warnings)*

### What `db_migration_engine.py --audit` Performs:
1. **Polyglot Schema Extraction:** Scans `schema.prisma`, Drizzle (`pgTable`/`mysqlTable`/`sqliteTable`), TypeORM (`@Entity`), SQLAlchemy/Django/SQLModel classes, and `.sql` files without LLM token burn.
2. **Structural Delta Calculation:** Compares discovered tables and columns against the previous snapshot in `.agent/db-schema-ledger.json` (`added_tables`, `modified_tables`, `removed_tables`, `added_columns`, `removed_columns`).
3. **10-Rule Security & Zero-Downtime Audit:** Scans for destructive DDL, `NOT NULL` without `DEFAULT`, missing primary keys, unindexed foreign keys, plaintext password/PII columns, missing `WHERE` clauses on `UPDATE`/`DELETE`, hardcoded DB URIs, and SQL injection sinks.

---

## Stage 2: Deterministic Executable SQL Compilation (`--compile-sql`)

Whenever Stage 1 reports schema changes (`"schema_changed": true`) or when the user requests a database change, compile the idempotent migration artifact:

```bash
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"
```
- Writes a timestamped migration file into `.agent/migrations/` (or inspects your newly created `.sql` migration).
- Emits a structured JSON payload containing `up_sql`, `down_sql`, and `delivery_markdown` ready to embed in your final response.

---

## Stage 3: Mandatory Final Response SQL Delivery Template

When closing any turn that involves database schema changes, your final message to the user MUST include the executable SQL section formatted using this exact structure:

````markdown
### 🗄️ SQL Ejecutable de Migración (`<dialect>` | `<migration_name>`)

```sql
-- ============================================================================
-- [UP MIGRATION] Cambios de Esquema (Idempotente / Transaccional)
-- ============================================================================
BEGIN;

CREATE TABLE IF NOT EXISTS ...;
ALTER TABLE ... ADD COLUMN IF NOT EXISTS ...;
CREATE INDEX IF NOT EXISTS ...;

COMMIT;

-- ============================================================================
-- [DOWN / ROLLBACK] Script de Reversión Segura
-- ============================================================================
-- BEGIN;
-- ALTER TABLE ... DROP COLUMN IF EXISTS ...;
-- COMMIT;
```
````

---

## Common Database Gotchas & Vibecoding Edge Cases

- **Soft Deletes (`deleted_at`):** If a table includes `deleted_at`, all standard read queries and unique indexes must account for `WHERE deleted_at IS NULL` so deactivated records do not leak or block re-registration.
- **Multi-Tenant Isolation (`tenant_id` / `org_id`):** Every query and mutation on a tenant-scoped table must filter by `tenant_id` (or enforce PostgreSQL Row-Level Security `ENABLE ROW LEVEL SECURITY`).
- **Foreign Key Deadlocks:** Always create an index on foreign key columns (`CREATE INDEX idx_<table>_<fk> ON <table>(<fk>);`) to prevent table-level locks during parent deletes or updates.
- **Cross-Service ID Naming:** Verify whether primary keys are referenced as `id`, `user_id`, `uid`, or `account_id` across `.agent/db-schema-ledger.json` and `.agent/backend-ledger.json` before writing JOINs.

---

## Quick CLI Reference

| Command | Action |
| :--- | :--- |
| `db_migration_engine.py --root . --audit` | Parse schemas, compute delta vs ledger, and run 10 DB security rules |
| `db_migration_engine.py --root . --compile-sql --dialect <d> --name <n>` | Generate idempotent `UP` + `DOWN` executable SQL from schema delta |
| `db_migration_engine.py --root . --snapshot-schema` | Lock current schema state as the baseline in `.agent/db-schema-ledger.json` |
| `db_migration_engine.py --root . --register-query --id <q> --sql "..."` | Save a verified parameterized query pattern in `.agent/db-schema-ledger.json` |
| `db_migration_engine.py --root . --status` | Show current `db_gate`, detected dialect, table count, and pending deltas |

Consult `references/REFERENCE.md` for dialect type mappings (`PostgreSQL`, `MySQL`, `SQLite`), zero-downtime Expand-Contract patterns, and RLS templates.
