# Архитектор API, MCP и CLI (`api-mcp-cli-architect`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Категория](https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B5%D0%B3%D0%BE%D1%80%D0%B8%D1%8F-arquitectura-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный полиглотный архитектор гексагонального транспорта (`--lang python|ts|js|go|rust`), ориентированный на безопасность генератор (`--scaffold-suite` / `--scaffold`), аудитор протоколов по 21 правилу, маршрутизатор внешней документации `/llms.txt`/`.md` (`--reach-doc`) и движок обнаружения недостающих MCP-клиентов (`--check-mcp-reach`) (`v1.2.0`).

---

## Обзор

`api-mcp-cli-architect` предотвращает фрагментацию эндпоинтов, скрытое отравление MCP, небезопасные CLI-обёртки и утечки через инъекции промптов из сырого HTML в процессе вайбкодинга. Он считывает проверенные доменные сервисы из `.agent/backend-ledger.json`, централизует инварианты безопасности в `contracts.py` / `contracts.ts`, проверяет все 3 транспортных уровня (оценка риска `0–100` в `.agent/interface-ledger.json`), очищает внешнюю документацию в `.agent/recovery-vault/` и формирует защищённые конфигурации `.mcp.json` для недостающих возможностей.

---

## Ключевые возможности

- **Унифицированный гексагональный транспортный пакет (`--scaffold-suite`):** Генерирует согласованные модули `contracts`, `api_router`, `mcp_server` и `cli_main` (Python или TypeScript), подключённые к `.agent/backend-ledger.json`.
- **Щит безопасности API, MCP и CLI из 21 правила (`--audit`):** Проверяет защиту аутентификации, SSRF, ошибки RFC 9457, чистоту `stdio` в MCP, отравление AutoMalTool/RTL, `AML.T0086`, `CVE-2025-6514`, запрет `shell=True` в CLI, `build_sanitized_env()`, `--dry-run`, `--timeout` и `--json`.
- **Безопасный доступ к внешней документации и санитизация (`--reach-doc`):** Маршрутизирует запросы через зеркала `.md` и `/llms.txt` (с проверками SSRF и поддержкой `SENTINEL_ABCT_TOKEN` для `docs.bysentinel.dev`), удаляет скрипты/Unicode/инъекции промптов и сохраняет очищенные дайджесты в `.agent/recovery-vault/`.
- **Обнаружение недостающих MCP-клиентов (`--check-mcp-reach --intent`):** Проверяет `.mcp.json` на пробелы в возможностях (`browser-automation`, `live-docs`, `web-research`, `database`, `repository`, `observability`) и выдаёт закреплённые по версиям конфигурации `.mcp.json` без секретов.
- **Шлюз автообновления (24 ч):** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и тихим резервным режимом без сети.

---

## Структура каталога

```text
api-mcp-cli-architect/
├── SKILL.md                      # Канонический контракт навыка и инварианты транспорта
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Документация на испанском языке
├── README.fr.md                  # Документация на французском языке
├── README.ru.md                  # Документация на русском языке
├── README.zh.md                  # Документация на упрощённом китайском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── interface_engine.py       # Гексагональный генератор и аудитор безопасности по 21 правилу
├── assets/                       # Каталог локального кеша и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Схема гексагональной архитектуры и матрица 21 правила
```

---

## Использование и CLI-команды

```bash
# 0. Проверка обновлений навыка (Этап 0)
python3 skills/api-mcp-cli-architect/scripts/check_update.py --soft

# 1. Полный или дельта-аудит по 21 правилу для API, MCP (.mcp.json + серверы) и CLI
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit --mode delta
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --status

# 2. Генерация унифицированного гексагонального транспортного пакета из 4 файлов (Python или TypeScript)
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold-suite python --name "core-gateway" --output-dir src/interfaces

# 3. Генерация отдельных защищённых адаптеров
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold mcp-ts --name "billing-mcp" --output src/interfaces/mcp_server.ts

# 4. Безопасный запрос внешней документации и поиск недостающих MCP-клиентов
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --reach-doc "https://docs.bysentinel.dev"
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --check-mcp-reach --intent "browser-automation"
```

---

## Установка

```bash
./scripts/install-skill.sh --skill api-mcp-cli-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
