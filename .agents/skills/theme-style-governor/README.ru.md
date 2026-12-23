# Универсальный контроллер тем, стилей и адаптивности (`theme-style-governor`)

[![Version](https://img.shields.io/badge/version-2.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Универсальная визуальная архитектура, дизайн-токены W3C, выбираемая политика `--theme-policy` (`dual-os | dark-only | light-only | multi-theme`), **100% защита адаптивности** и **независимая от библиотек и эстетики защита плавности UX 60fps Zero-CLS** (`v2.2.0`).

---

## Обзор

`theme-style-governor` централизует все стили в выбранном пользователем главном каталоге (`styles` или `themes`), разделённом на 7 специализированных подпапок (`tokens/`, `themes/`, `base/`, `layouts/`, `components/`, `utilities/`, `adapters/`) с единой точкой входа `@layer` в `index.css`. Навык ограничивает темы исключительно файлами `light.json` и `dark.json`, автоматически следует настройкам ОС или браузера (`system` по умолчанию до ручного переключения), запрещает жёстко зашитые стили и блокирует ошибки адаптивной вёрстки.

---

## Ключевые возможности

- **Строгий главный каталог и 7 подпапок (`--configure`):** Разворачивает `/styles/` или `/themes/` вместе с [`assets/themes-presets.json`](assets/themes-presets.json) (только `light` и `dark`).
- **Автоопределение темы ОС (`--compile`):** Генерирует правила `@media (prefers-color-scheme: dark)` в `base/variables.css`, защиту от мерцания zero-FOUC `adapters/fouc-guard.js` и реактивный контроллер `adapters/theme-switcher.ts`.
- **100% нативная защита адаптивности (`layouts/responsive.css`):** Включает mobile-first брейкпоинты `320px–4K`, отступы для вырезов экрана `env(safe-area-inset-*)`, сенсорные области `44x44px` (`2.75rem`) через `@media (pointer: coarse)`, `.table-responsive` и защиту от переполнения i18n.
- **Сканеры захардкоженных стилей, адаптивности и плавности 60fps (`--scan-hardcoded`, `--scan-responsive`, `--scan-motion`):** Блокирует сырые литералы `#hex`/`rgb()`, инлайн-стили, стандартные цветовые утилиты Tailwind, отсутствие тега `<meta name="viewport">`, фиксированную ширину в пикселях (`>320px`), ловушки `100vh`/`100vw`, таблицы `<table>` без обёртки, жёсткие сетки, `transition: all`, CPU-анимации layout, медленные длительности (`>=400ms`), линейный easing и сдвиги CLS для `<img>` без зарезервированных размеров.
- **Независимая от эстетики защита 60fps (`utilities/animations.css`):** Предоставляет изоляцию GPU-слоёв (`.gpu-layer`), переходы монтирования `@starting-style` (`.motion-enter`), тактильное сжатие при нажатии (`--scale-press`), перелив `.skeleton-box` (`contain: layout paint`) и `prefers-reduced-motion` без привязки к какой-либо UI-библиотеке или дизайн-системе.
- **Полный аудит-шлюз (`--audit`):** Проверяет 100% паритет токенов `light` <-> `dark`, контрастность WCAG AA (`>= 4.5:1`), отсутствие захардкоженных стилей, нарушений адаптивности и ловушек плавности 60fps.
- **24-часовая проверка обновлений:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и автономным фоллбэком.

---

## Структура каталогов

```text
theme-style-governor/
├── SKILL.md                      # Канонический контракт навыка и 6 инвариантов
├── README.md                     # Основная документация на английском
├── README.es.md                  # Зеркало документации на испанском
├── README.fr.md                  # Зеркало документации на французском
├── README.ru.md                  # Зеркало документации на русском
├── README.zh.md                  # Зеркало документации на упрощённом китайском
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── theme_manager.py          # Конфигуратор, компилятор и аудитор хардкода/адаптивности
├── assets/
│   └── themes-presets.json       # Официальные пресеты light (Alabaster Crisp) и dark (Carbon Slate)
└── references/
    └── REFERENCE.md              # Карта 7 подпапок, автоопределение ОС и правила сканеров
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/theme-style-governor/scripts/check_update.py

# 1. Просмотреть официальные пресеты light и dark
python3 skills/theme-style-governor/scripts/theme_manager.py --list-themes

# 2. Настроить главный каталог ('styles' или 'themes'), режимы и основную тему
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name styles --modes both --primary dark

# 3. Нормализовать разрозненные CSS-файлы и просканировать хардкод / адаптивность / 60fps
python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion

# 4. Запустить полный аудит-шлюз проверки (exit 0 только при полной синхронизации)
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

---

## Установка

```bash
./scripts/install-skill.sh --skill theme-style-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
