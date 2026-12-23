# Губернатор Блокировки Спецификаций (`spec-lock-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный фиксатор функциональности, блокировщик инвариантов AST/полиглотных контрактов, журнал архитектурных решений (ADR) и компилятор передачи контекста между сессиями (`v1.1.0`), предотвращающий потерю памяти между сессиями и скрытые регрессии в рабочих процессах vibecoding.

---

## Обзор

`spec-lock-governor` замораживает одобренные пользователем модули и архитектурные решения в `.agent/spec-locks.json`. При блокировке типа `interface` агенты могут проводить внутренний рефакторинг или добавлять новые возможности, но не могут нарушить заблокированные сигнатуры, маршруты, CLI-флаги или regex-инварианты. С помощью `--record-adr` и `--compile-handoff` команды также сохраняют записи ADR со статусом `ACCEPTED`/`SUPERSEDED`, автоматически отображаемые при `--pre-flight`, и формируют сверхкомпактный `.agent/CONTEXT_HANDOFF.md` (<250 токенов) для разных ИИ-сред разработки.

---

## Ключевые Возможности

- **Блокировка контрактов Interface и Strict (`--lock --mode interface|strict`):** Извлекает публичные AST-сигнатуры (Python, TS/JS, Go, Rust, Shell), JSON-ключи, HTTP-эндпоинты и CLI-`--flags` либо SHA-256 хеши.
- **Журнал архитектурных решений (`--record-adr`, `--list-adrs`, `--supersede-adr`):** Сохраняет записи `ADR-NNN` в `.agent/spec-locks.json` и автоматически выводит подходящие `ACCEPTED` ADR во время `--pre-flight`.
- **Межсессионная передача контекста (`--compile-handoff`):** Компилирует `.agent/CONTEXT_HANDOFF.md` (<250 токенов) из состояния Git, ADR, блокировок и смежных шлюзов `.agent/*.json`.
- **Семантические regex-инварианты (`--must-contain`, `--must-not-contain`) и щит плоскости управления (`--shield-control-plane`):** Защищает критические шаблоны и файлы `AGENTS.md`/`CLAUDE.md`/`catalog.schema.json`.
- **Предполётные предупреждения и пост-редакционный шлюз (`--pre-flight`, `--verify`):** Сопоставляет зависимые на 1 переходе из `.agent/topology-index.json` и блокирует регрессии до релиза.
- **Эволюция под контролем человека (`--refresh-lock`, `--unlock`) и 24-часовая проверка обновлений (`scripts/check_update.py`).**

---

## Структура Каталогов

```text
spec-lock-governor/
├── SKILL.md                      # Канонический контракт навыка и правила разблокировки человеком
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркало документации на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с 24-часовым кэшем
│   └── spec_lock_engine.py       # Блокировщик контрактов, AST-верификатор и щит плоскости управления
├── assets/                       # Каталог локального кэша обновлений и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Арифметика совместимости сигнатур и каталог кодов ошибок
```

---

## Использование и Команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/spec-lock-governor/scripts/check_update.py --soft

# 1. Защитить файлы плоскости управления репозитория и заморозить контракты функций
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --shield-control-plane
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . \
  --lock --feature "core-engine" --mode interface --files src/service.py --must-contain "@require_auth"

# 2. Проверить активные ограничения блокировки перед редактированием
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --pre-flight src/service.py

# 3. Проверить рабочее дерево на соответствие всем активным блокировкам и просмотреть реестр
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --verify
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --status

# 4. Обновить или снять блокировку только после явного разрешения пользователя
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --refresh-lock "core-engine" --reason "Одобренное обновление параметра"
```

---

## Установка

```bash
./scripts/install-skill.sh --skill spec-lock-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
