# SEO、AEO 与 GEO 内容架构师 (`seo-aeo-geo-content-architect`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-contenido-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

搜索引擎优化（**SEO**）、答案引擎优化（**AEO**）与生成式引擎优化（**GEO**）内容架构师，支持可选可见性策略 `--visibility-policy`（`public-growth | selective-ai | private-noindex`）、可定制叙事基调 `--tone-profile`、JSON-LD `@graph` 校验以及爬虫治理（`v1.1.0`）。

---

## 概述

`seo-aeo-geo-content-architect` 统筹网页文案、产品/服务落地页、支柱页面、案例研究、元数据与结构化数据的编排与规范，确保内容在传统 Google 搜索、AI Overviews、精选摘要以及生成式引擎（ChatGPT、Perplexity、Gemini、Claude）中均能获得稳定排名与引用。

---

## 核心能力

- **RAG 分块与 GEO-Bench 检查器（`--lint`）：** 审计标题层级、实体密度、可扫读性、直接回答式首段以及 E-E-A-T 2.0 句法规则。
- **JSON-LD `@graph` 校验器（`--validate-schema`）：** 对照 [`assets/jsonld-graph-template.json`](assets/jsonld-graph-template.json) 与 [`references/schema-graph-spec.md`](references/schema-graph-spec.md) 校验互联的 Schema.org 实体图谱。
- **AI 爬虫与 `llms.txt` 治理（`--governance`）：** 审计 `robots.txt` 中检索型爬虫与训练型爬虫的访问策略，并检查 `llms.txt` 就绪状态。
- **分引擎适配矩阵：** 在 [`references/engine-adaptation-matrix.md`](references/engine-adaptation-matrix.md) 与 [`assets/output-blueprint.md`](assets/output-blueprint.md) 中提供各引擎专项参考手册。
- **24 小时自检更新门控：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
seo-aeo-geo-content-architect/
├── SKILL.md                              # 规范技能契约与触发条件
├── README.md                             # 英文主文档
├── README.es.md                          # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py                   # 24 小时缓存更新检查门控
│   └── seo_geo_aeo_engine.py             # 内容 Lint、JSON-LD 与爬虫治理引擎
├── assets/
│   ├── jsonld-graph-template.json        # 互联 Schema.org @graph 模板
│   └── output-blueprint.md               # 结构化编辑交付物蓝图
└── references/
    ├── engine-adaptation-matrix.md       # 分引擎优化规则（Google、ChatGPT、Perplexity 等）
    ├── geo-eeat-syntactic-rules.md       # RAG 分块与 E-E-A-T 2.0 写作规范
    └── schema-graph-spec.md              # JSON-LD @graph 实体技术规范
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（第 0 阶段）
python3 skills/seo-aeo-geo-content-architect/scripts/check_update.py

# 1. 按 SEO、AEO 与 GEO 标准检查 Markdown/HTML 内容质量
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --lint --file path/to/page.md

# 2. 校验 JSON-LD @graph 结构化数据
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --validate-schema --file path/to/schema.json

# 3. 检查项目根目录的 robots.txt 与 llms.txt 治理策略
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --governance --domain https://example.com
```

---

## 安装

```bash
./scripts/install-skill.sh --skill seo-aeo-geo-content-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
