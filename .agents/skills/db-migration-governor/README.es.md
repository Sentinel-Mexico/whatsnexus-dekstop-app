# Gobernador de Migraciones BD y SQL (`db-migration-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Auditor determinista de esquemas de bases de datos, cortafuegos DDL *zero-downtime* y compilador de migraciones ejecutables (`v1.1.0`) para **12 motores SQL y NoSQL** con políticas seleccionables (`--id-strategy`, `--delete-policy`, `--tenancy-policy`).

---

## Resumen

`db-migration-governor` evita desincronización silenciosa de esquemas, bloqueos en tablas productivas y entregas de código ORM sin su SQL correspondiente durante sesiones de vibecoding. Extrae modelos desde Prisma (`schema.prisma`), Drizzle (`pgTable`/`mysqlTable`/`sqliteTable`), ORMs Python (SQLAlchemy/SQLModel/Django) y archivos `.sql` hacia `.agent/db-schema-ledger.json`, audita 10 reglas de seguridad y compila el script completo `UP` + `ROLLBACK` listo para entregarse en la respuesta final (`Clarity Override`).

---

## Capacidades Clave

- **Descubrimiento Políglota y Diff O(Delta) (`--audit`):** Analiza Prisma, Drizzle, ORMs Python y SQL DDL sin saturar la ventana de contexto del LLM.
- **Entrega Obligatoria de SQL Ejecutable (`--compile-sql`):** Genera scripts `UP` y `DOWN` idempotentes y transaccionales en `.agent/migrations/` junto con `delivery_markdown` listo para copiar y ejecutar.
- **Cortafuegos de Seguridad y Zero-Downtime (10 Reglas):** Bloquea `DROP`/`TRUNCATE` sin aprobación, URIs con credenciales hardcodeadas, interpolación SQL (`CWE-89`), `ADD COLUMN ... NOT NULL` sin `DEFAULT`, columnas `password`/PII en texto plano, tablas sin llave primaria, `DELETE`/`UPDATE` sin `WHERE`, llaves foráneas sin índice, omisiones de `deleted_at`/`tenant_id` e índices sin `CONCURRENTLY`/`IF NOT EXISTS`.
- **Registro de Consultas Verificadas (`--register-query`):** Almacena plantillas parametrizadas seguras en `.agent/db-schema-ledger.json` rechazando concatenaciones inseguras.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
db-migration-governor/
├── SKILL.md                      # Contrato canónico YAML y regla de entrega SQL
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── db_migration_engine.py    # Parser políglota, auditor de 10 reglas y compilador SQL
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Guía Expand-Backfill-Contract y matriz de 10 reglas
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/db-migration-governor/scripts/check_update.py --soft

# 1. Descubrir esquemas ORM/SQL, calcular diff vs ledger y auditar 10 reglas
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# 2. Compilar SQL ejecutable idempotente UP + ROLLBACK
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"

# 3. Registrar consulta parametrizada y consultar estado del ledger
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --register-query --id "fetch_active_tenant_users" \
  --sql "SELECT id, email, role FROM users WHERE tenant_id = $1 AND deleted_at IS NULL LIMIT 50;"
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --status
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill db-migration-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
