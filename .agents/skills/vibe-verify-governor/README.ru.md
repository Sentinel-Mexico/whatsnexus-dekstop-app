# Контроллер проверки времени выполнения (`vibe-verify-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-calidad-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Детерминированный шлюз проверки времени выполнения (`shell=False`), брандмауэр против галлюцинаций, строгая 3-фазная дисциплина `ub-mode` (`--ub-gate`: `CRAP < 10`, минимальная правка, сила утверждений, `--mutate-check`), полиглот-TDD (`--audit-tdd`, `--scaffold-test` для Python, TS/JS, Go, Rust), корневой smoke build, гибкий E2E (Playwright, Cypress, `--e2e-cmd`) и автоматический выключатель (*circuit breaker*, `v1.4.0`).

---

## Обзор

`vibe-verify-governor` закрывает разрыв между прикладными навыками (*Domain Skills*) и `semver-governor`. Перед принятием любого результата или релиза он создаёт недеструктивные теневые снимки Git (`--snapshot`), сканирует изменённые файлы на усечённые ИИ заглушки, конфликты слияния, отладчики и секреты (`--audit-slop`), оценивает цикломатическую сложность ($CC \le 10$), CRAP < 10, глубину вложенности, недостижимый код и дубликаты DRY (`--audit-clean`), компилирует изменённые файлы вместе с зависимыми на расстоянии 1 шага (`--verify`), запускает тесты с таймаутом (`--test-cmd`) и переводит *circuit breaker* в состояние `OPEN` при повторяющихся сбоях.

---

## Ключевые возможности

- **Предполётные теневые снимки (`--snapshot`):** Фиксирует неизменяемые контрольные точки `git stash create` в `.agent/verify-ledger.json` без изменения истории ветки.
- **Брандмауэр Anti-Slop и безопасности (`--audit-slop`):** Блокирует ленивое усечение многоточиями от LLM, нереализованные заглушки агента, маркеры конфликтов Git, забытые вызовы `debugger`/`breakpoint()`, битые локальные импорты и учётные данные с высокой энтропией ($H \ge 3.65$).
- **Шлюз Clean Code, сложности и CRAP < 10 (`--audit-clean`):** Вычисляет цикломатическую сложность Маккейба для Python/полиглот-кода, индекс CRAP по упоминаниям в тестах, глубину вложенности (`> 4`), длину (`> 65`), арность параметров (`> 6`), недостижимый код и 8-строчные дубликаты DRY.
- **Полиглот-проверка радиуса поражения (`--verify`):** Сверят зависимые модули `in<-` в `.agent/topology-index.json` и проверяет Python (`ast` + `py_compile`), JSON (`json.loads`), POSIX Bash (`bash -n`), Node JS (`node --check`), TypeScript (`tsc --noEmit`) и Rust (`cargo check`).
- **Строгий шлюз `ub-mode` и теневое мутационное тестирование (`--ub-gate`, `--audit-minimal-edit`, `--audit-assertions`, `--mutate-check`):** Требует минимального объёма изменений diff (`<=65%`), `CRAP < 10`, отсутствия DRY-клонов, содержательных нетавтологичных утверждений и лёгкого однооператорного мутационного тестирования с безусловным побайтовым восстановлением.
- **Замкнутый цикл TDD и генерация каркасов тестов (`--audit-tdd`, `--scaffold-test`):** Проверяет наличие парных модульных тестов (`test_*.py`, `*.test.ts`) для рабочих модулей и создаёт детерминированные заготовки `unittest`/`vitest` для публичных символов.
- **Корневой Smoke Build и Playwright E2E (`--smoke-build`, `--scaffold-e2e`, `--e2e`):** Запускает `npx tsc --noEmit` + `npm run build` (или нативную корневую сборку) из `/` и headless-тесты Playwright E2E с перехватом `console.error`, `pageerror` и HTTP `>= 500`, передавая сбои в `.agent/verify-ledger.json`.
- **Изолированный исполнитель тестов с таймаутом (`--test-cmd`, `--timeout`):** Фильтрует разрушительные команды оболочки, очищает чувствительные переменные окружения, применяет жёсткие таймауты и архивирует сырые логи в `.agent/recovery-vault/`.
- **Предохранитель против спирали сбоев (`--rollback`, `--reset-circuit`):** Автоматически переходит в `OPEN` после 2 одинаковых отпечатков ошибок подряд или 3 последовательных сбоев, требуя отката к снимку или анализа первопричины.
- **24-часовая проверка обновлений:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и автономным фоллбэком.

---

## Структура каталогов

```text
vibe-verify-governor/
├── SKILL.md                      # Канонический контракт навыка и протокол верификации
├── README.md                     # Основная документация на английском
├── README.es.md                  # Зеркало документации на испанском
├── README.fr.md                  # Зеркало документации на французском
├── README.ru.md                  # Зеркало документации на русском
├── README.zh.md                  # Зеркало документации на упрощённом китайском
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── verify_engine.py          # Детерминированный брандмауэр, компилятор, песочница и выключатель
├── assets/                       # Каталог локального кеша и ресурсов времени выполнения
└── references/
    └── REFERENCE.md              # Формальный контракт, выключатель и спецификация безопасности
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/vibe-verify-governor/scripts/check_update.py --soft

# 1. Создать недеструктивный снимок перед внесением правок
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"

# 2. Запустить статический брандмауэр anti-slop и аудит сложности Clean Code CRAP < 10 / DRY
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-slop
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-clean

# 3. Запустить шлюз ub-mode, мутационную проверку, TDD, корневой smoke build и verify
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-tdd
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --smoke-build
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --audit-clean --test-cmd "bash ./scripts/validate-skills.sh"

# 4. Откатиться к последнему чистому снимку или проверить/сбросить автоматический выключатель
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --status
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "Первопричина устранена"
```

---

## Установка

```bash
./scripts/install-skill.sh --skill vibe-verify-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
