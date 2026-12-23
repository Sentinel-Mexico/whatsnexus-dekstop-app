# Контроллер экономии токенов (`token-economy-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Двунаправленный контроллер бюджета входных и выходных токенов (`v1.4.0`) с инкрементальным топологическим индексированием, постоянным AST-реестром CodeLedger и точечным извлечением символов (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`), карантинным делегированием скриптов с SHA-256 (`--register-script` / `--delegate-script`), восстанавливаемыми дайджестами, сжатыми итогами *unslop* и криптографической передачей/возобновлением сессии (`--handoff` / `--resume`).

---

## Обзор

`token-economy-governor` устраняет слепое сканирование всего репозитория, повторное чтение неизменённых файлов, потерю сессии при исчерпании квоты и многословный шум. С помощью `economy_engine.py` он обновляет `.agent/TOPOLOGY_MATRIX.md` за $O(\Delta)$, отслеживает чтения и правки в `.agent/session-codeledger.json` (`--record-touch` / `--session-ledger`), делегирует однотипные рефакторинги в `.agent/auto-scripts/` (`--delegate-script`), компилирует очищенный от секретов `.agent/HANDOFF.md` и проверяет `tree_sig` при возобновлении (`--handoff` / `--resume`), архивирует подробные логи (`--exec-digest` / `--restore`) и формирует краткие итоги ходов *unslop* (`--turn-summary` / `--profile`).

---

## Ключевые возможности

- **Инкрементальная топологическая карта (`--ensure`, `--sync`):** Определяет изменённые файлы по быстрым сигнатурам содержимого и дерева, обновляя карты межфайловых зависимостей символов за $O(\Delta)$.
- **Точечные запросы подграфов (`--query`):** Извлекает только прямых вызывающих и вызываемых участников на заданной глубине `--depth` вокруг целевого файла перед редактированием.
- **Постоянный AST CodeLedger и точечное извлечение символов (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`):** Сохраняет SHA-256 `node_sig`, активные фрагменты `git diff` и карты строк символов AST/полиглот-кода (`L_start-L_end`) в `.agent/codeledger.json`, позволяя агентам читать отдельные функции и классы без повторного открытия целых файлов.
- **Передача контекста между агентами и криптографическое возобновление (`--handoff`, `--resume`):** Компилирует состояние L1/L2/L3 (`<300` токенов) в `.agent/HANDOFF.md` + `.agent/handoff-state.json` (редактируя учётные данные и ABCT-токены) и проверяет `tree_sig` при запуске следующей сессии.
- **Карантинное делегирование локальных скриптов (`--list-scripts`, `--register-script`, `--delegate-script`):** Проверяет правила безопасности AST и лексики (блокируя сетевой выход, баннеры самоотравления, `shell=True`, `eval`, изменение плоскости управления), подписывает скрипты SHA-256 в `.agent/auto-scripts-registry.json`, очищает переменные окружения от секретов и возвращает компактные результаты (`<120` токенов).
- **Итоги хода *Unslop* и профили (`--turn-summary`, `--profile`):** Формирует компактные JSON-вердикты `git diff --stat`, сохраняя SQL-блоки `db-migration-governor` и таблицы подтверждений `sec-perf-governor` (`Clarity Override`).
- **Хранилище восстанавливаемых дайджестов команд (`--exec-digest`, `--restore`) и сжатие (`--shrink-doc`):** Сохраняет полные подробные логи на диске, сжимая markdown-контракты.
- **24-часовая проверка обновлений:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и тихим автономным фоллбэком.

---

## Структура каталогов

```text
token-economy-governor/
├── SKILL.md                      # Канонический контракт навыка и двунаправленные правила unslop
├── README.md                     # Основная документация на английском
├── README.es.md                  # Зеркало документации на испанском
├── README.fr.md                  # Зеркало документации на французском
├── README.ru.md                  # Зеркало документации на русском
├── README.zh.md                  # Зеркало документации на упрощённом китайском
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── economy_engine.py         # Движок инкрементальной DSM-топологии, CodeLedger, делегирования и хранилища
├── assets/                       # Каталог локального кеша и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Схема топологии, протокол хранилища и профили вывода
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка
python3 skills/token-economy-governor/scripts/check_update.py --soft

# 1. Инициализировать или инкрементально синхронизировать топологическую карту репозитория
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync

# 2. Синхронизировать CodeLedger, проверить запись и извлечь отдельный символ
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger src/app.py
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --read-symbol src/app.py:verify_token

# 3. Просмотреть, зарегистрировать в карантине, делегировать пакетный скрипт и получить итог unslop
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --register-script .agent/auto-scripts/batch_rename.py --desc "Пакетное переименование"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --delegate-script batch_rename.py --script-args "--dry-run"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary

# 4. Скомпилировать передачу квоты/контекста и криптографически возобновить сессию
python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
  --handoff --goal "Миграция auth middleware" --completed "Шаг 1" --in-progress "Шаг 2" --next "Проверить"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
```

---

## Установка

```bash
./scripts/install-skill.sh --skill token-economy-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
