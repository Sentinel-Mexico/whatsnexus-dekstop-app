# Губернатор синхронизации кластера (`cluster-sync-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Категория](https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B5%D0%B3%D0%BE%D1%80%D0%B8%D1%8F-gobernanza-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Сверка каталога кластера, аудитор паритета двуязычной документации EN/ES и аудитор семантических коллизий триггеров (`v1.1.0`), поддерживающий синхронизацию между `skills/*/SKILL.md`, `scripts/check_update.py`, `catalog.json` и всеми файлами README во всех навыках кластера.

---

## Ключевые возможности

- **Сверка версий каталога (`--reconcile-catalog --auto-fix`):** Проверяет и устраняет расхождения версий по каждому навыку между `SKILL.md`, `check_update.py` и `catalog.json`.
- **Паритет двуязычной документации (`--verify-bilingual-docs`):** Проверяет строки таблиц в README на EN/ES, бейджи кластера и навыков, переключатели языков и локализованные ссылки.
- **Семантический аудит коллизий триггеров (`--audit-triggers`):** Измеряет попарное пересечение Жаккара по всем полям `description` навыков и выявляет конфликтующие триггеры до релиза.
- **Нулевые внешние зависимости:** Работает исключительно на стандартной библиотеке Python 3.10+.

---

## Использование

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
