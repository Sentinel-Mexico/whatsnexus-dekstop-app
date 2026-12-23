# Artisan Web Design (`artisan-web-design`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Категория](https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B5%D0%B3%D0%BE%D1%80%D0%B8%D1%8F-diseno-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Унифицированный навык веб-дизайна без «ИИ-шаблонности» (anti-AI-slop) с опциональными архетипами (`--archetype custom`, `--brand-override`), копирайт-файрволом, инженерией современной веб-платформы, защищённым конвертером `.pptx` (защита от Zip-Bomb и Zip-Slip) и HTML-презентациями 16:9 (`v1.2.0`).

---

## Обзор

`artisan-web-design` предотвращает появление однотипных, шаблонных ИИ-интерфейсов за счёт маршрутизации архетипов по типу бизнеса (`--deal`), структурированных контрактов `DESIGN.md` / `PRODUCT.md`, современных нативных Web Platform API (`OKLCH`, `light-dark()`, `@container`, CSS subgrid, View Transitions, Popover, нативный `<dialog>`), визуального и текстового файрвола из 19 сигналов, а также детерминированного аудита исходного кода через `design_engine.py --lint`.

---

## Ключевые возможности

- **18 отобранных эстетических архетипов:** Определены в [`assets/archetypes.json`](assets/archetypes.json) вместе с базовыми перцептивными токенами в [`assets/tokens-base.css`](assets/tokens-base.css).
- **Маршрутизация по типу бизнеса (`--deal`):** Подбирает палитру, типографику, ритм сетки и структуру hero-секции в зависимости от ниши и режима.
- **Сборка на основе контрактов (`--init-contracts`):** Генерирует структурированные спецификации `DESIGN.md` и `PRODUCT.md` до написания UI-кода.
- **Детерминированный сканер Anti-Slop и Legacy (`--lint`):** Выявляет шаблонные клише, запрещённые визуальные паттерны и устаревшие конструкции CSS/JS в целевой кодовой базе.
- **Нативные HTML-презентации 16:9 и PPTX-конвертер на stdlib (`--scaffold-slides`, `--convert-pptx`, `--lint-slides`):** Создаёт слайды `1920x1080` (`16:9`) без внешних зависимостей с View Transitions, навигацией `G`/`F`/`S`/клавиатурой, экспортом в PDF через `@media print`, разбором `.pptx` на стандартной библиотеке Python и проверкой когнитивной плотности (60–80 слов).
- **Углублённые справочники по запросу (`--guide`):** Загружает только нужные разделы из `references/`, минимизируя расход токенов контекста.
- **Шлюз автообновления (24 ч):** Включает [`scripts/check_update.py`](scripts/check_update.py) для проверки удалённой версии с локальным кешированием и автономным резервным режимом.

---

## Структура каталога

```text
artisan-web-design/
├── SKILL.md                              # Канонический контракт навыка и рабочий процесс
├── README.md                             # Основная документация на английском языке
├── README.es.md                          # Документация на испанском языке
├── README.fr.md                          # Документация на французском языке
├── README.ru.md                          # Документация на русском языке
├── README.zh.md                          # Документация на упрощённом китайском языке
├── scripts/
│   ├── check_update.py                   # Шлюз проверки обновлений с кешем на 24 ч
│   └── design_engine.py                  # Детерминированный движок архетипов, контрактов и линтинга
├── assets/
│   ├── archetypes.json                   # 18 отобранных архетипов веб-дизайна
│   └── tokens-base.css                   # Базовые перцептивные токены OKLCH и light-dark()
└── references/
    ├── business-routing-plans.md         # Планы маршрутизации и макетов по типу бизнеса
    ├── design-md-spec.md                 # 9-секционная спецификация DESIGN.md
    ├── gates-and-sloplint.md             # 19 anti-AI сигналов и правила sloplint
    ├── modern-web-platform.md            # Руководство по Baseline и современным Web API
    └── steer-playbooks.md                # Тактические плейбуки (/bolder, /distill и др.)
```

---

## Использование и CLI-команды

```bash
# 0. Проверка обновлений навыка (Этап 0)
python3 skills/artisan-web-design/scripts/check_update.py

# 1. Подбор плана архетипа под тип бизнеса
python3 skills/artisan-web-design/scripts/design_engine.py --deal --kind saas-devtools

# 2. Инициализация контрактов DESIGN.md и PRODUCT.md
python3 skills/artisan-web-design/scripts/design_engine.py --init-contracts --target .

# 3. Аудит исходного кода на паттерны AI-slop и legacy
python3 skills/artisan-web-design/scripts/design_engine.py --lint --target ./src

# 4. Создание, конвертация (.pptx) и аудит нативных HTML-презентаций 16:9 (1920x1080)
python3 skills/artisan-web-design/scripts/design_engine.py --root . --scaffold-slides --title "Architecture Deck" --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --convert-pptx deck.pptx --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --lint-slides slides.html

# 5. Загрузка конкретного справочного руководства по запросу
python3 skills/artisan-web-design/scripts/design_engine.py --guide --mode modern-web-platform
```

---

## Установка

```bash
./scripts/install-skill.sh --skill artisan-web-design --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
