# Универсальный архитектор проектов и губернатор Grill-Me (`project-architect-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Универсальный архитектор мультиустройственных проектов, полиглотный генератор структуры (`scaffolder`) и систематический интервьюер `grill-me` по дереву решений (`v2.1.0`), управляемый `.agent/project-blueprint.json` с полной свободой выбора пользователя.

---

## Обзор

`project-architect-governor` проверяет архитектурные решения на прочность ещё до написания кода с помощью **инспекции Codebase-First** (`--inspect`) и **раундов по границам** (`--grill-tree`) с аргументированными рекомендуемыми ответами, а затем детерминированно разворачивает настраиваемую структуру репозитория для 6 типов проектов, 5 форм-факторов устройств и 3 режимов жизненного цикла (`new`, `adaptation`, `integration`).

---

## Ключевые возможности

- **Протокол границ `grill-me`:** Никогда не задаёт вопросы, ответы на которые уже есть в кодовой базе (`--inspect`), обходит ветви проектирования раундами по границам, разделяет *grillable* и *ungrillable* решения и фиксирует терминологию домена в `GLOSSARY.md`.
- **6 шаблонов проектов + 5 наложений для устройств:** Определены в [`assets/repo-templates.json`](assets/repo-templates.json) для `website`, `webapp`, `mobile_app`, `desktop_app`, `api_backend` и `hybrid_ecosystem`, а также `phone`, `tablet`, `desktop`, `tv` (интерфейс 10-Foot D-Pad UI) и `watch` (OLED-интерфейс быстрого просмотра).
- **Динамическое рукопожатие с экосистемой:** Обнаруживает установленных родственных губернаторов и автоматически запускает `i18n-governor` (`/locale/`) и `theme-style-governor` (`/<styles|themes>/` + CSS-наложения для устройств) во время `--scaffold`.
- **Git и архитектурный доктор (`--doctor`):** Проверяет наличие веток `main` и `dev`, обязательных папок `/src/{img,video,audio,icons}/` и `/locale/`, корневых артефактов и `.agent/project-blueprint.json`.
- **Шлюз самообновления раз в 24 часа:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и тихим резервным режимом при отсутствии сети.

---

## Структура каталога

```text
project-architect-governor/
├── SKILL.md                      # Канонический контракт Grill-Me и рабочий процесс scaffolding
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркальная документация на испанском языке
├── scripts/
│   ├── architect_engine.py       # Движок инспекции, Grill-Tree, Scaffolder и Doctor
│   └── check_update.py           # Шлюз проверки обновлений с кэшем на 24 часа
├── assets/
│   └── repo-templates.json       # 6 шаблонов проектов, 5 наложений для устройств и ветви grill
└── references/
    └── REFERENCE.md              # Дерево мультиустройственных каталогов и матрица форм-факторов
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/project-architect-governor/scripts/check_update.py

# 1. Инспекция рабочего пространства (Codebase-First) и обнаруженных губернаторов
python3 skills/project-architect-governor/scripts/architect_engine.py --inspect

# 2. Сгенерировать динамические вопросы границ Grill-Me для типа проекта и устройств
python3 skills/project-architect-governor/scripts/architect_engine.py --grill-tree \
  --mode new --type webapp --devices "phone,tablet,desktop,tv,watch"

# 3. Развернуть шаблон + наложения устройств + рукопожатие с i18n/theme-style
python3 skills/project-architect-governor/scripts/architect_engine.py --scaffold \
  --mode new --type webapp --devices "desktop,phone" --primary-lang es --target-langs "en,pt"

# 4. Проверить структуру репозитория на соответствие .agent/project-blueprint.json
python3 skills/project-architect-governor/scripts/architect_engine.py --doctor
```

---

## Установка

```bash
./scripts/install-skill.sh --skill project-architect-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
