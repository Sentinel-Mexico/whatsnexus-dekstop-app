# Губернатор Git Push и двойных списков изменений (`git-push-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Интерактивный оркестратор Git push и нечувствительный к регистру синхронизатор двойных списков изменений (`v2.1.0`), нативно интегрированный с `semver-governor` (`.agent/semver-ledger.json`) и `version-sync`.

---

## Обзор

`git-push-governor` запускается строго по завершении рабочего цикла задачи для проверки локальных и удалённых веток Git (`--discover`), подтверждения целевого назначения (`dev`, `main`, `both`, конкретная ветка или `none`) с пользователем, идемпотентного обновления `changelog.md` и/или `changelog-dev.md` по стандарту Keep a Changelog, выполнения pre-push хуков синхронизации, создания атомарного релизного коммита, отправки в удалённый репозиторий и закрытия активного цикла SemVer.

---

## Ключевые возможности

- **Обнаружение веток и реестра (`--discover`):** Выводит изменения рабочего дерева, доступные локальные ветки, активную ветку, имена удалённых репозиториев и метаданные цикла из `.agent/semver-ledger.json`.
- **Идемпотентная синхронизация двойного changelog (`--sync-changelog`):** Обновляет `changelog.md` (`main`) и/или `changelog-dev.md` (`dev`) без дублирования заголовков `## [version]`.
- **Pre-Push хуки губернатора (`--execute`):** Автоматически запускает `version-sync` и хуки индексации репозитория перед индексацией (`staging`) и коммитом.
- **Безопасная отправка в несколько веток:** Поддерживает отправку в одну ветку (`dev` или `main`), синхронизированную двойную отправку (`both`) или отмену только локально (`none`).
- **Шлюз самообновления раз в 24 часа:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и тихим резервным режимом при отсутствии сети.

---

## Структура каталога

```text
git-push-governor/
├── SKILL.md                      # Канонический контракт навыка и шлюз активации
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркальная документация на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с кэшем на 24 часа
│   └── push_governor.py          # Детерминированный движок веток, changelog и push
└── references/
    └── REFERENCE.md              # Техническая справка и правила формата changelog
```

---

## Использование и команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/git-push-governor/scripts/check_update.py

# 1. Обнаружить ветки, изменения рабочего дерева и состояние реестра SemVer
python3 skills/git-push-governor/scripts/push_governor.py --discover

# 2. Обновить файлы changelog локально без коммита и отправки
python3 skills/git-push-governor/scripts/push_governor.py --sync-changelog main

# 3. Выполнить атомарную синхронизацию changelog, хуки, коммит и отправку
python3 skills/git-push-governor/scripts/push_governor.py --execute main
python3 skills/git-push-governor/scripts/push_governor.py --execute both
python3 skills/git-push-governor/scripts/push_governor.py --execute none
```

---

## Установка

```bash
./scripts/install-skill.sh --skill git-push-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
