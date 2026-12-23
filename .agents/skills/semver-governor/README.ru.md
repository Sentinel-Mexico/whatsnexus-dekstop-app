# Полиглотный Губернатор SemVer (`semver-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Полиглотный губернатор семантического версионирования (**SemVer 2.0.0**) и жизненного цикла релизов (`v2.1.0`) с детерминированным анализом влияния `git diff`, резервным переключением на реестр/полиглотные манифесты без принуждения к `package.json` и контролем достижения рубежа `1.0.0`.

---

## Обзор

`semver-governor` автоматизирует управление семантическими версиями в `package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json` и `version.txt`. Он эвристически оценивает влияние изменений (`--analyze-impact`), сохраняет метаданные активного цикла в `.agent/semver-ledger.json` для предотвращения двойного повышения версии в рамках одной задачи, поддерживает пререлизы `alpha`/`beta`/`rc` и метаданные сборки, а также напрямую интегрируется с `version-sync` и `git-push-governor`.

---

## Ключевые Возможности

- **Детерминированный анализатор влияния diff (`--analyze-impact`):** Рекомендует повышение `major`, `minor` или `patch` на основе индексированных и неиндексированных изменений в репозитории.
- **Антиинфляционный реестр цикла:** Фиксирует `base_version` и `new_version` в `.agent/semver-ledger.json`, чтобы итеративные правки корректно переклассифицировали (`--reclassify`) или откатывали (`--rollback`) версию вместо её искусственного завышения.
- **Контроль продакшн-рубежа `>= 1.0.0`:** Поддерживает выпуск пре-`1.0.0` и пререлизных артефактов в чистые стабильные релизы с помощью `--finalize`.
- **Обнаружение полиглотных манифестов (`--init-manifest`, `--bump`):** Нативно синхронизирует строки версий в манифестах разных языков и текстовом файле `version.txt`.
- **24-часовой шлюз самообновления:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и автономным отказоустойчивым режимом.

---

## Структура Каталогов

```text
semver-governor/
├── SKILL.md                      # Канонический контракт навыка и правила SemVer
├── README.md                     # Основная документация на английском языке
├── README.es.md                  # Зеркало документации на испанском языке
├── scripts/
│   ├── check_update.py           # Шлюз проверки обновлений с 24-часовым кэшем
│   └── semver_bump.py            # Полиглотный движок повышения версий, анализа влияния и реестра
└── references/
    └── REFERENCE.md              # Спецификация SemVer 2.0.0 и контракт реестра
```

---

## Использование и Команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/semver-governor/scripts/check_update.py

# 1. Просмотреть текущие манифесты и активный реестр SemVer
python3 skills/semver-governor/scripts/semver_bump.py --status

# 2. Эвристически проанализировать влияние git diff
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact

# 3. Выполнить повышение версии SemVer (patch | minor | major | prerelease)
python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reason "Добавлен новый функциональный модуль"

# 4. При необходимости переклассифицировать или откатить активный цикл
python3 skills/semver-governor/scripts/semver_bump.py --reclassify --bump major --reason "Несовместимое изменение API"
python3 skills/semver-governor/scripts/semver_bump.py --rollback
```

---

## Установка

```bash
./scripts/install-skill.sh --skill semver-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
