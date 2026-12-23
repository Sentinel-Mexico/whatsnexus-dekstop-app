# SEO, AEO & GEO Content Architect (`seo-aeo-geo-content-architect`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-contenido-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Search Engine Optimization (**SEO**), Answer Engine Optimization (**AEO**), and Generative Engine Optimization (**GEO**) architect with selectable `--visibility-policy` (`public-growth | selective-ai | private-noindex`), customizable `--tone-profile`, JSON-LD `@graph` validation, and crawler governance (`v1.1.0`).

---

## Overview

`seo-aeo-geo-content-architect` governs web copy, service/product landing pages, pillar articles, case studies, metadata, and structured data so content ranks cleanly across traditional Google search, AI Overviews, featured snippets, and generative engines (ChatGPT, Perplexity, Gemini, Claude).

---

## Key Capabilities

- **RAG Chunking & GEO-Bench Linter (`--lint`):** Audits heading hierarchy, entity density, scannability, direct-answer lead paragraphs, and E-E-A-T 2.0 syntactic rules.
- **JSON-LD `@graph` Validator (`--validate-schema`):** Validates interconnected Schema.org entities against [`assets/jsonld-graph-template.json`](assets/jsonld-graph-template.json) and [`references/schema-graph-spec.md`](references/schema-graph-spec.md).
- **AI Bot & `llms.txt` Governance (`--governance`):** Audits `robots.txt` policies for retrieval crawlers vs. training bots and validates `llms.txt` readiness.
- **Engine-Specific Adaptation Matrices:** Reference playbooks in [`references/engine-adaptation-matrix.md`](references/engine-adaptation-matrix.md) and [`assets/output-blueprint.md`](assets/output-blueprint.md).
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
seo-aeo-geo-content-architect/
├── SKILL.md                              # Canonical skill contract & activation criteria
├── README.md                             # Primary English documentation
├── README.es.md                          # Spanish mirror documentation
├── scripts/
│   ├── check_update.py                   # 24h cached update check gate
│   └── seo_geo_aeo_engine.py             # Content lint, JSON-LD & crawler governance engine
├── assets/
│   ├── jsonld-graph-template.json        # Interconnected Schema.org @graph template
│   └── output-blueprint.md               # Structured editorial deliverable blueprint
└── references/
    ├── engine-adaptation-matrix.md       # Per-engine optimization rules (Google, ChatGPT, Perplexity, etc.)
    ├── geo-eeat-syntactic-rules.md       # RAG chunking & E-E-A-T 2.0 writing guidelines
    └── schema-graph-spec.md              # JSON-LD @graph entity specification
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/seo-aeo-geo-content-architect/scripts/check_update.py

# 1. Lint Markdown/HTML content for SEO, AEO & GEO quality
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --lint --file path/to/page.md

# 2. Validate JSON-LD @graph structured data
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --validate-schema --file path/to/schema.json

# 3. Inspect robots.txt and llms.txt governance for a project root
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --governance --domain https://example.com
```

---

## Installation

```bash
./scripts/install-skill.sh --skill seo-aeo-geo-content-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
