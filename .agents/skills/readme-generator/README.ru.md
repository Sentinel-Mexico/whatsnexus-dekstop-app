# Универсальный полиглотный генератор README (`readme-generator`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-documentacion-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Полиглотный генератор `README.md` промышленного уровня, динамически определяющий бренд, автора и лицензию из `.agent/project-blueprint.json`, `LICENSE` и манифестов проекта (`v2.1.0`).

---

## Обзор

`readme-generator` извлекает реальную телеметрию репозитория — манифесты, `.agent/semver-ledger.json`, каталоги `skills/`, словари `/locale/`, ключи `.env.example` и визуальные ассеты — запрашивая за один пакетный шаг целевой язык (`Английский`, `Испанский` или `Двуязычное зеркало`) и опциональные модули, сохраняя пользовательские блоки `SENTINEL:CUSTOM`, соблюдая периодичность обновления каждые 5 записей changelog и гарантируя отсутствие битых относительных ссылок.

---

## Ключевые возможности

- **Пакетный выбор языка и модулей (`--inspect`):** Позволяет выбрать основной английский + испанское зеркало (`Двуязычное зеркало`), только испанский или только английский вместе с 3 опциональными модулями (Сравнительная таблица, Mermaid-диаграмма архитектуры и безопасности, Структура репозитория).
- **Шлюз изоляции обновлений версии:** Детерминированно возвращает `reason: "version_bump_only"`, если diff затрагивает только номера версий, строго делегируя задачу в `version-sync`.
- **Периодичность в 5 изменений и сброс счётчика (`--reset-counter`):** Отслеживает накопление записей changelog через [`assets/readme-state.json`](assets/readme-state.json), поддерживая актуальность README каждые 5 релизов.
- **Сохранение пользовательских блоков:** Защищает написанные вручную разделы, ограниченные тегами `<!-- SENTINEL:CUSTOM:START -->` и `<!-- SENTINEL:CUSTOM:END -->`.
- **Аудитор ссылок и плейсхолдеров после записи (`--verify`):** Проверяет локальные ссылки на файлы и блокирует неразрешённые плейсхолдеры или пустые шаблоны.
- **Шлюз самообновления раз в 24 часа:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и автономным резервным режимом.

---

## Структура каталога

```text
readme-generator/
├── SKILL.md                      # Канонический контракт навыка и протокол пакетного запроса
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркальная документация на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кэшем на 24 часа
│   └── readme_engine.py          # Полиглотный экстрактор метаданных, шлюз периодичности и аудитор ссылок
├── assets/
│   └── readme-state.json         # Состояние счётчика периодичности changelog
└── references/
    └── REFERENCE.md              # Схема разделов, каталог бейджей и правила проверки
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/readme-generator/scripts/check_update.py

# 1. Проинспектировать телеметрию проекта, периодичность changelog и причину активации
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# 2. Проверить сгенерированный README.md или его зеркало на битые ссылки и плейсхолдеры
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.es.md

# 3. Сбросить счётчик периодичности 5 изменений после обновления документации
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter
```

---

## Установка

```bash
./scripts/install-skill.sh --skill readme-generator --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
