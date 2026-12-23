# Губернатор бэкенд-ядра (`backend-core-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Категория](https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B5%D0%B3%D0%BE%D1%80%D0%B8%D1%8F-arquitectura-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный полиглотный губернатор бэкенд-ядра (16+ языков), с выбираемым стилем архитектуры `--arch-style` (`hexagonal`, `clean`, `mvc`, `serverless`, `minimal-script` и др.), контролем паритета переменных окружения и доменных сервисов (`v1.1.0`), экспортирующий `.agent/backend-ledger.json`.

---

## Обзор

`backend-core-governor` укрепляет внутреннее ядро бэкенд-систем во время высокоскоростного вайбкодинга. До того как внешние протокольные слои REST/GraphQL, MCP или CLI обернут бизнес-логику, он проверяет 100% паритет переменных окружения с `.env.example`, блокирует серверные секреты под публичными префиксами фронтенда, устраняет временные мок-заглушки в продакшн-сервисах, проверяет SQL/ORM-миграции и устойчивость к ошибкам, а также экспортирует проверенный каталог `handshake_catalog`.

---

## Ключевые возможности

- **Паритет контракта окружения и граница клиента (`--audit-env`, `--sync-env-example`):** Извлекает обращения к переменным окружения в Python, JS/TS, Go, Rust, PHP и Shell, выявляет отсутствующие объявления, блокирует серверные секреты с префиксами `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_`/`REACT_APP_` и безопасно генерирует заполнители в `.env.example`.
- **Гигиена против моков (`--audit-mocks`):** Выявляет захардкоженные коллекции `mock*`/`fake*`, оставшиеся комментарии-заглушки БД и симулированные задержки внутри продакшн-сервисов вне тестовых каталогов.
- **Безопасность слоя данных и миграций (`--audit-data`):** Инвентаризирует сущности Prisma, SQLAlchemy/Django/SQLModel, Drizzle и SQL DDL, обнаруживая незащищённые выражения `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` и тихие блоки `except: pass` / `catch {}`.
- **Устойчивость сервисов (`--audit`):** Использует AST-анализ Python для поиска исходящих HTTP-вызовов (`requests`, `httpx`, `urlopen`) без явного параметра `timeout=`.
- **Реестр согласования для последующих этапов (`.agent/backend-ledger.json`):** Публикует проверенные `env_contracts`, `data_models` и `domain_services` для генераторов API, MCP и CLI.
- **Шлюз автообновления (24 ч):** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и тихим резервным режимом без сети.

---

## Структура каталога

```text
backend-core-governor/
├── SKILL.md                      # Канонический контракт навыка и 5 инвариантов
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Документация на испанском языке
├── README.fr.md                  # Документация на французском языке
├── README.ru.md                  # Документация на русском языке
├── README.zh.md                  # Документация на упрощённом китайском языке
├── scripts/
│   ├── backend_engine.py         # Движок паритета окружения, анти-моков, данных и handshake
│   └── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
├── assets/                       # Каталог локального кеша и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Разделение архитектуры, таблица правил и схема handshake
```

---

## Использование и CLI-команды

```bash
# 0. Проверка обновлений навыка (Этап 0)
python3 skills/backend-core-governor/scripts/check_update.py --soft

# 1. Полный или дельта-аудит бэкенд-ядра и экспорт .agent/backend-ledger.json
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta

# 2. Целевой аудит или безопасное заполнение недостающих ключей в .env.example
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-env
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-mocks
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-data
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example

# 3. Просмотр состояния шлюза бэкенда и счётчиков handshake
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --status
```

---

## Установка

```bash
./scripts/install-skill.sh --skill backend-core-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
