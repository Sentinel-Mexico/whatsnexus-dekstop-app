# Архитектор Контента SEO, AEO и GEO (`seo-aeo-geo-content-architect`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-contenido-0EA5E9?style=for-the-badge)](../README.ru.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Архитектор поисковой оптимизации (**SEO**), оптимизации для систем ответов (**AEO**) и генеративных систем (**GEO**) с выбираемой политикой `--visibility-policy` (`public-growth | selective-ai | private-noindex`), настраиваемым профилем тона `--tone-profile`, валидацией JSON-LD `@graph` и управлением краулерами (`v1.1.0`).

---

## Обзор

`seo-aeo-geo-content-architect` управляет веб-копирайтингом, лендингами продуктов и услуг, опорными (pillar) страницами, кейсами, метаданными и структурированными данными, обеспечивая уверенное ранжирование как в классическом поиске Google, AI Overviews и расширенных сниппетах, так и в генеративных системах (ChatGPT, Perplexity, Gemini, Claude).

---

## Ключевые Возможности

- **Линтер RAG-чанкинга и GEO-Bench (`--lint`):** Проверяет иерархию заголовков, плотность сущностей, удобство беглого чтения, вводные абзацы с прямым ответом и синтаксические правила E-E-A-T 2.0.
- **Валидатор JSON-LD `@graph` (`--validate-schema`):** Проверяет взаимосвязанные сущности Schema.org по шаблону [`assets/jsonld-graph-template.json`](assets/jsonld-graph-template.json) и спецификации [`references/schema-graph-spec.md`](references/schema-graph-spec.md).
- **Управление ИИ-ботами и `llms.txt` (`--governance`):** Аудирует политики `robots.txt` для краулеров поиска (retrieval) в сравнении с ботами обучения и проверяет готовность `llms.txt`.
- **Матрицы адаптации под конкретные движки:** Справочные руководства в [`references/engine-adaptation-matrix.md`](references/engine-adaptation-matrix.md) и [`assets/output-blueprint.md`](assets/output-blueprint.md).
- **24-часовой шлюз самообновления:** Включает [`scripts/check_update.py`](scripts/check_update.py) с локальным кэшированием и тихим автономным отказоустойчивым режимом.

---

## Структура Каталогов

```text
seo-aeo-geo-content-architect/
├── SKILL.md                              # Канонический контракт навыка и критерии активации
├── README.md                             # Основная документация на английском языке
├── README.es.md                          # Зеркало документации на испанском языке
├── scripts/
│   ├── check_update.py                   # Шлюз проверки обновлений с 24-часовым кэшем
│   └── seo_geo_aeo_engine.py             # Движок линтинга контента, JSON-LD и управления краулерами
├── assets/
│   ├── jsonld-graph-template.json        # Шаблон взаимосвязанного графа Schema.org @graph
│   └── output-blueprint.md               # Схема структурированного редакционного результата
└── references/
    ├── engine-adaptation-matrix.md       # Правила оптимизации по движкам (Google, ChatGPT, Perplexity и др.)
    ├── geo-eeat-syntactic-rules.md       # Руководство по RAG-чанкингу и синтаксису E-E-A-T 2.0
    └── schema-graph-spec.md              # Спецификация сущностей JSON-LD @graph
```

---

## Использование и Команды CLI

```bash
# 0. Проверить обновления навыка (Этап 0)
python3 skills/seo-aeo-geo-content-architect/scripts/check_update.py

# 1. Проверить Markdown/HTML-контент на соответствие стандартам SEO, AEO и GEO
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --lint --file path/to/page.md

# 2. Провалидировать структурированные данные JSON-LD @graph
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --validate-schema --file path/to/schema.json

# 3. Проверить политики robots.txt и llms.txt для корня проекта
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --governance --domain https://example.com
```

---

## Установка

```bash
./scripts/install-skill.sh --skill seo-aeo-geo-content-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Каталог навыков](../README.ru.md) · [Корень кластера](../../README.ru.md) · [Контракт (`SKILL.md`)](SKILL.md)
