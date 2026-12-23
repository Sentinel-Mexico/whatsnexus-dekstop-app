# Универсальный синхронизатор версий (`version-sync`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-automatizacion-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Универсальный полиглот-синхронизатор версий и аудитор расхождений (*drift*, `v2.1.0`), связанный с `.agent/semver-ledger.json`, `pubspec.yaml`, `pyproject.toml`, `Cargo.toml`, `composer.json` и `version.txt`, с защитой журналов изменений и lock-файлов.

---

## Обзор

`version-sync` обеспечивает полную согласованность номера версии в текстовых файлах версий (`version.txt`, `VERSION`), полиглот-манифестах (`package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`), фронтенд-компонентах интерфейса, константах в коде и бейджах README. Исторические примечания к релизам и lock-файлы пакетов автоматически защищены от непреднамеренных изменений.

---

## Ключевые возможности

- **Двойное разрешение через реестр Ledger:** Считывает `base_version` и `new_version` напрямую из `.agent/semver-ledger.json` (или принимает явные флаги `--from-version` / `--to-version`).
- **Агностическое обнаружение целей (`--discover`):** Формирует и поддерживает [`assets/version-manifest.json`](assets/version-manifest.json) по манифестам, константам кода и бейджам.
- **Защита неприкосновенных файлов:** Автоматически исключает `CHANGELOG*.md`, `changelog*.md`, lock-файлы и бинарные артефакты; изолирует `skills/`, если не передан `--include-skills`.
- **Проверка расхождений и атомарный откат (`--verify`, `--rollback`):** Подтверждает отсутствие устаревших строк версий или детерминированно восстанавливает чистое предыдущее состояние.
- **24-часовая проверка обновлений:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кешированием и автономным фоллбэком.

---

## Структура каталогов

```text
version-sync/
├── SKILL.md                      # Канонический контракт навыка и политика защиты
├── README.md                     # Основная документация на английском
├── README.es.md                  # Зеркало документации на испанском
├── README.fr.md                  # Зеркало документации на французском
├── README.ru.md                  # Зеркало документации на русском
├── README.zh.md                  # Зеркало документации на упрощённом китайском
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кешем на 24 ч
│   └── sync_version.py           # Движок обнаружения, распространения, проверки и отката
├── assets/
│   └── version-manifest.json     # Обнаруженные отслеживаемые расположения версий
└── references/
    └── REFERENCE.md              # Техническая справка и правила исключения
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/version-sync/scripts/check_update.py

# 1. Обнаружить отслеживаемые цели версий в репозитории
python3 skills/version-sync/scripts/sync_version.py --discover

# 2. Распространить новую SemVer-версию из .agent/semver-ledger.json
python3 skills/version-sync/scripts/sync_version.py --sync

# 3. Проверить отсутствие расхождений (drift) версий в отслеживаемых файлах
python3 skills/version-sync/scripts/sync_version.py --verify

# 4. При необходимости откатить синхронизированные файлы к base_version
python3 skills/version-sync/scripts/sync_version.py --rollback
```

---

## Установка

```bash
./scripts/install-skill.sh --skill version-sync --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
