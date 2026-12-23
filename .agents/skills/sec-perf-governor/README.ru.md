# Губернатор Безопасности и Производительности (`sec-perf-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-seguridad-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный аудитор безопасности, адверсариальный верификатор уязвимостей и губернатор производительности выполнения (`v1.0.0`) с аддитивным отслеживанием покрытия в `.agent/sec-perf-ledger.json` и контролем применения исправлений человеком (human-in-the-loop).

---

## Обзор

`sec-perf-governor` объединяет аддитивный поиск уязвимостей по 10 классам OWASP, CWE, AI/LLM и исчерпания ресурсов со строгой адверсариальной верификацией. Неизменённые файлы повторно используют свою 16-символьную SHA-256 запись покрытия `node_sig`, опровергнутые ложные срабатывания подавляются через `rejected_fingerprints`, неподтверждённые зацепки получают статус `needs_validation` без завышения критичности, а любые изменения исходного кода блокируются до явного одобрения человеком с сохранением визуального оформления и UX.

---

## Ключевые Возможности

- **Аддитивное дельта- и полное сканирование (`--scan --mode delta|full`):** Картирует границы доверия (`HTTP_ENDPOINT`, `CLI_OR_ARGV_INPUT`, `WEBHOOK_OR_RPC`, `AI_LLM_BOUNDARY`, `FILE_OR_STORAGE_INGEST`) и сканирует изменённые файлы плюс зависимые на 1 переходе из `.agent/topology-index.json`.
- **10 классов поиска проблем безопасности и производительности:** Выявляет SQLi (`CWE-89`), инъекции команд/кода (`CWE-78/94`), XSS (`CWE-79`), небезопасную десериализацию (`CWE-502`), стоки выполнения AI/LLM (`CWE-94`), секреты с высокой энтропией (`CWE-798`), обходы CORS/TLS (`CWE-942`), Prototype Pollution (`CWE-1321`), блокирующий синхронный I/O, циклы N+1 (через Python AST), частые таймеры, ReDoS (`CWE-1333`) и неограниченные запросы.
- **Трёхсостоянийные адверсариальные вердикты (`--record-verdict`):** Обеспечивает статусы `confirmed` (с трассировкой `source -> sink` и критичностью), `needs_validation` (с `unresolved_fact` и критичностью `null`) или `rejected` (архивируется по отпечатку).
- **Проверка целостности реестра и нейтральные отчёты (`--validate-ledger`, `--export-report`):** Проверяет инварианты `.agent/sec-perf-ledger.json` и экспортирует `.agent/SEC_PERF_REPORT.md`.
- **Сохранение UX и шлюз одобрения человеком:** Блокирует автоматическое патчевание во время аудита и защищает дизайн-токены и анимации, управляемые `artisan-web-design` и `theme-style-governor`.
- **24-часовой шлюз самообновления:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и автономным отказоустойчивым режимом.

---

## Структура Каталогов

```text
sec-perf-governor/
├── SKILL.md                      # Канонический контракт навыка и шлюз одобрения человеком
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркало документации на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с 24-часовым кэшем
│   └── sec_perf_engine.py        # Аддитивный сканер, AST/regex-анализатор и валидатор реестра
├── assets/                       # Каталог локального кэша обновлений и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Таксономия 10 классов поиска и правила сохранения UX
```

---

## Использование и Команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/sec-perf-governor/scripts/check_update.py --soft

# 1. Запустить аддитивное сканирование (delta-режим для vibecoding или полный аудит репозитория)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full

# 2. Зафиксировать адверсариальный вердикт для выявленного кандидата
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH --trace "input -> sink"

# 3. Проверить целостность реестра, статус шлюза и экспортировать отчёт в Markdown
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --status
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --export-report
```

---

## Установка

```bash
./scripts/install-skill.sh --skill sec-perf-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
