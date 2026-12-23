# Database & SQL Migration Governor — Zero-Downtime DDL & Security Reference

## 1. The Mandatory Executable SQL Delivery Rule (`docs.bysentinel.dev` Alignment)

In Sentinel Mexico infrastructures (where applications and databases run on contracted hosting environments behind Cloudflare CDN/WAF), ORM changes alone are never sufficient. Every turn that modifies a database schema MUST deliver the complete, copy-pasteable `UP` and `DOWN` SQL block in the final user response.

- **Idempotency Requirement:** Use `CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS` (PostgreSQL), and `CREATE INDEX IF NOT EXISTS` so re-running a script never crashes halfway.
- **Transactional Atomicity:** Wrap migrations in `BEGIN; ... COMMIT;` blocks (note: in PostgreSQL, `CREATE INDEX CONCURRENTLY` must run outside a transaction block).

---

## 2. Zero-Downtime Expand-Backfill-Contract Pattern

Never add a `NOT NULL` column without a default or rename a live column in a single destructive step:

1. **Expand:** `ALTER TABLE users ADD COLUMN IF NOT EXISTS phone_e164 TEXT;` (nullable).
2. **Backfill:** Update existing rows in batches (`UPDATE users SET phone_e164 = ... WHERE phone_e164 IS NULL;`).
3. **Contract:** Enforce the constraint (`ALTER TABLE users ALTER COLUMN phone_e164 SET NOT NULL;`).

---

## 3. The 10 Deterministic Database Security Rules

| Rule Code | Severity | Threat / Failure Mode Prevented |
| :--- | :--- | :--- |
| `DB_DESTRUCTIVE_DDL_UNAPPROVED` | `CRITICAL` | Unapproved `DROP TABLE`, `DROP COLUMN`, or `TRUNCATE` in SQL migrations |
| `DB_DESTRUCTIVE_SCHEMA_DROP_DETECTED` | `CRITICAL` | Removal of existing tables or columns detected in ORM schema delta vs `.agent/db-schema-ledger.json` |
| `DB_HARDCODED_CONNECTION_URI` | `CRITICAL` | Hardcoded `postgres://`, `mysql://`, `mongodb+srv://`, or `redis://` URIs with credentials in source code |
| `DB_RAW_SQL_INTERPOLATION` | `CRITICAL` | CWE-89 SQL injection via string concatenation or f-strings/template literals |
| `DB_NOT_NULL_WITHOUT_DEFAULT` | `HIGH` | Adding a `NOT NULL` column without a `DEFAULT` value on an existing table |
| `DB_PLAINTEXT_CREDENTIAL_OR_PII_COLUMN` | `HIGH` | Storing raw `password`, `cvv`, `card_number`, or `secret_key` instead of `password_hash` / `encrypted_*` |
| `DB_MISSING_PRIMARY_KEY` | `HIGH` | Tables or ORM models declared without a Primary Key (`PRIMARY KEY` / `@id`) |
| `DB_DELETE_OR_UPDATE_WITHOUT_WHERE` | `HIGH` | Accidental full-table wipe via `DELETE FROM` or `UPDATE` lacking a `WHERE` clause |
| `DB_UNINDEXED_FOREIGN_KEY` | `MEDIUM` | Foreign keys (`*_id`) lacking an index, causing full-table scans on JOINs and lock contention |
| `DB_SOFT_DELETE_OR_TENANT_FILTER_GAP` | `MEDIUM` | Omitting `WHERE deleted_at IS NULL` or `tenant_id = $1` on multi-tenant / soft-delete tables |
| `DB_NON_CONCURRENT_INDEX_ON_LARGE_TABLE` | `LOW` | Creating indexes without `CONCURRENTLY` (PostgreSQL/CockroachDB) or `IF NOT EXISTS` |

## v1.1.0 Selectable Engine & Schema Policies (`database_profile`)
- **Dialects:** `postgresql`, `mysql`, `mariadb`, `sqlite`, `mssql`, `oracle`, `cockroachdb`, `mongodb`, `dynamodb`, `firestore`, `redis`, `custom` (auto-reads `.agent/project-blueprint.json` `database_profile.engine`).
- **Policies:** `id_strategy` (`uuid-v7`, `uuid-v4`, `ulid`, `cuid2`, `bigint-auto`, `int-auto`, `custom`), `delete_policy` (`soft-delete`, `hard-delete`, `hybrid`), `tenancy_policy` (`single-tenant`, `multi-tenant-column`, `multi-tenant-rls`, `multi-tenant-schema`). Choosing `hard-delete` or `single-tenant` suppresses `DB_SOFT_DELETE_OR_TENANT_FILTER_GAP`.
