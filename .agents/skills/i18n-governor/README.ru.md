# Универсальный губернатор интернационализации и локализации (`i18n-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-localizacion-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Универсальный губернатор интернационализации (`i18n`) и локализации (`v2.1.0`) с поддержкой любого `--source-locale`, белого списка `custom_brand_terms` из `.agent/project-blueprint.json` и каталога из 51 языка + BCP-47 в `/locale/`.

---

## Обзор

`i18n-governor` устраняет зашитые в код строки пользовательского интерфейса, объединяет разрозненные каталоги переводов (`locales/`, `i18n/`, `messages/`) в `/locale/` (с изоляцией по рабочим пространствам в монорепозиториях), извлекает оптимизированные диффы недостающих ключей, блокирует непереведённые копии из базового языка, проверяет динамические плейсхолдеры `{var}` и требует 100% паритета ключей по всем настроенным языкам до завершения задачи.

---

## Ключевые возможности

- **Основной язык + каталог из 51 языка:** На базе [`assets/languages-51.json`](assets/languages-51.json) с сохранением конфигурации в `.agent/i18n-config.json`.
- **Каноническая нормализация в `/locale/` (`--normalize-dirs`):** Аккуратно переносит устаревшие папки переводов в `/locale/` по доменам без смешивания областей frontend, backend и API.
- **Сканер Zero-Hardcoding (`--scan-hardcoded`):** Проверяет исходные файлы JSX/TSX/Vue/HTML/Python для выявления зашитого текста UI перед переводом.
- **Экономные к токенам диффы и патчи (`--get-diff`, `--apply-patch`):** Извлекает только отсутствующие ключи и атомарно применяет патчи к целевым словарям `.json`.
- **Шлюз 100% паритета и плейсхолдеров (`--audit`):** Отклоняет отсутствующие ключи, идентичные нелокализованные строки-заглушки и повреждённые интерполяции `{var}`.
- **Шлюз самообновления раз в 24 часа:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и автономным резервным режимом.

---

## Структура каталога

```text
i18n-governor/
├── SKILL.md                      # Канонический контракт навыка и 5 столпов управления
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркальная документация на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кэшем на 24 часа
│   └── i18n_manager.py           # Детерминированный конфигуратор, сканер и аудитор i18n
├── assets/
│   └── languages-51.json         # Официальный каталог 51 языка по стандарту ISO
└── references/
    └── REFERENCE.md              # Техническая справка и правила изоляции доменов в монорепозиториях
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/i18n-governor/scripts/check_update.py

# 1. Настроить основной и целевые языки
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary es --targets "en,pt,fr,de"

# 2. Нормализовать устаревшие каталоги i18n в /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 3. Просканировать исходный код на наличие зашитых строк UI
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded

# 4. Извлечь отсутствующие ключи и применить патч к целевому языку
python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env frontend --target en
python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '{"nav.home":"Home"}' --env frontend --target en

# 5. Обязательный шлюз аудита 100% паритета
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

---

## Установка

```bash
./scripts/install-skill.sh --skill i18n-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
