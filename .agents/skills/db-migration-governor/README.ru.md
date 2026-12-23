# Губернатор миграций БД (`db-migration-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Категория](https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B5%D0%B3%D0%BE%D1%80%D0%B8%D1%8F-arquitectura-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный инструмент сравнения схем баз данных, DDL-файрвол безопасности *zero-downtime* и компилятор идемпотентных исполняемых миграций (`v1.1.0`) для **12 движков SQL и NoSQL** с настраиваемыми политиками `id_strategy`, `delete_policy` и `tenancy_policy`.

---

## Обзор

`db-migration-governor` устраняет скрытый дрейф схем, ошибки DDL с тяжёлыми блокировками и отсутствие скриптов миграций во время вайбкодинга. Он извлекает таблицы из Prisma (`schema.prisma`), Drizzle (`pgTable`/`mysqlTable`/`sqliteTable`), Python ORM (SQLAlchemy/SQLModel/Django) и обычных файлов `.sql` в `.agent/db-schema-ledger.json`, проверяет 10 детерминированных правил безопасности данных и zero-downtime, а также компилирует полные скрипты `UP` + `ROLLBACK` SQL, готовые для прямого включения в финальный ответ агента (`Clarity Override`).

---

## Ключевые возможности

- **Полиглотное обнаружение схем и O(Delta)-сравнение (`--audit`):** Разбирает Prisma, Drizzle, Python ORM и SQL DDL без переполнения контекстного окна LLM.
- **Обязательная выдача исполняемого SQL (`--compile-sql`):** Генерирует идемпотентные транзакционные SQL-скрипты `UP` и `DOWN` с временными метками в `.agent/migrations/`, а также структурированный блок `delivery_markdown`.
- **10-правильный файрвол безопасности данных и Zero-Downtime:** Блокирует несогласованные `DROP`/`TRUNCATE`, захардкоженные URI подключения к БД, интерполяцию сырых SQL-строк (`CWE-89`), `ADD COLUMN ... NOT NULL` без `DEFAULT`, открытое хранение столбцов `password`/PII, отсутствие первичных ключей, неограниченные `DELETE`/`UPDATE` без `WHERE`, неиндексированные внешние ключи, пропуски фильтрации *soft-delete*/*tenant* и неконкурентное создание индексов.
- **Реестр проверенных запросов (`--register-query`):** Сохраняет параметризованные шаблоны SQL-запросов в `.agent/db-schema-ledger.json`, отклоняя запросы с интерполяцией строк.
- **Шлюз автообновления (24 ч):** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и тихим резервным режимом без сети.

---

## Структура каталога

```text
db-migration-governor/
├── SKILL.md                      # Канонический контракт навыка и правило обязательной выдачи SQL
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Документация на испанском языке
├── README.fr.md                  # Документация на французском языке
├── README.ru.md                  # Документация на русском языке
├── README.zh.md                  # Документация на упрощённом китайском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── db_migration_engine.py    # Полиглотный парсер схем, аудитор 10 правил и компилятор SQL
├── assets/                       # Каталог локального кеша и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Руководство Expand-Backfill-Contract и матрица 10 правил
```

---

## Использование и CLI-команды

```bash
# 0. Проверка обновлений навыка (Этап 0)
python3 skills/db-migration-governor/scripts/check_update.py --soft

# 1. Обнаружение схем ORM/SQL, вычисление дельты относительно реестра и проверка 10 правил безопасности
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# 2. Компиляция идемпотентных SQL-скриптов UP + ROLLBACK для найденных изменений
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"

# 3. Регистрация проверенного параметризованного запроса и проверка состояния реестра
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --register-query --id "fetch_active_tenant_users" \
  --sql "SELECT id, email, role FROM users WHERE tenant_id = $1 AND deleted_at IS NULL LIMIT 50;"
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --status
```

---

## Установка

```bash
./scripts/install-skill.sh --skill db-migration-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
