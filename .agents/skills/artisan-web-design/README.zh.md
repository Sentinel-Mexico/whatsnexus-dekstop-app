# Artisan Web Design (`artisan-web-design`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![类别](https://img.shields.io/badge/%E7%B1%BB%E5%88%AB-diseno-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

一体化反 AI 套路（anti-AI-slop）网页设计技能，支持可选原型（`--archetype custom`、`--brand-override`）、文案防火墙、现代 Web 平台工程、防 Zip-Bomb/Zip-Slip 加固 `.pptx` 转换器以及 16:9 HTML 幻灯片生成（`v1.2.0`）。

---

## 概述

`artisan-web-design` 通过按业务类型路由设计原型（`--deal`）、结构化 `DESIGN.md` / `PRODUCT.md` 契约、现代原生 Web 平台 API（`OKLCH`、`light-dark()`、`@container`、CSS subgrid、View Transitions、Popover 与原生 `<dialog>`）、19 项文案/视觉防火墙信号，以及通过 `design_engine.py --lint` 执行确定性源码审计，杜绝千篇一律、模板化的 AI 前端界面。

---

## 核心能力

- **18 套精选美学原型：** 定义于 [`assets/archetypes.json`](assets/archetypes.json)，并在 [`assets/tokens-base.css`](assets/tokens-base.css) 中提供感知级设计令牌基准。
- **按业务类型路由（`--deal`）：** 根据目标业务类型和模式解析配色方案、字体排版、布局节奏和首屏（Hero）结构。
- **契约驱动构建（`--init-contracts`）：** 在编写 UI 代码前生成结构化的 `DESIGN.md` 与 `PRODUCT.md` 规范。
- **确定性反套路与旧语法扫描器（`--lint`）：** 在目标代码库中检测通用陈词滥调、禁用视觉模式以及过时的 CSS/JS 写法。
- **原生 16:9 HTML 演示文稿与标准库 PPTX 转换器（`--scaffold-slides`、`--convert-pptx`、`--lint-slides`）：** 生成零外部依赖的 `1920x1080`（`16:9`）幻灯片，支持 View Transitions、`G`/`F`/`S`/键盘导航、`@media print` PDF 导出、基于 Python 标准库的 `.pptx` 解析以及 60–80 词认知密度检查。
- **按需加载深度参考指南（`--guide`）：** 仅在需要时从 `references/` 加载特定章节，最大限度降低上下文令牌消耗。
- **24 小时自更新检查门禁：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持远程版本检查、本地缓存与离线静默回退。

---

## 目录结构

```text
artisan-web-design/
├── SKILL.md                              # 规范技能契约与工作流
├── README.md                             # 英文主文档
├── README.es.md                          # 西班牙语镜像文档
├── README.fr.md                          # 法语镜像文档
├── README.ru.md                          # 俄语镜像文档
├── README.zh.md                          # 简体中文镜像文档
├── scripts/
│   ├── check_update.py                   # 24 小时缓存更新检查门禁
│   └── design_engine.py                  # 确定性原型、契约与代码检查引擎
├── assets/
│   ├── archetypes.json                   # 18 套精选网页设计原型
│   └── tokens-base.css                   # 感知级 OKLCH 与 light-dark() 基准令牌
└── references/
    ├── business-routing-plans.md         # 按业务类型划分的路由与布局方案
    ├── design-md-spec.md                 # DESIGN.md 的 9 节规范
    ├── gates-and-sloplint.md             # 19 项反 AI 信号与 sloplint 规则
    ├── modern-web-platform.md            # Baseline 与现代 Web API 手册
    └── steer-playbooks.md                # 战术调优手册（/bolder、/distill 等）
```

---

## 使用方式与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/artisan-web-design/scripts/check_update.py

# 1. 为特定业务类型分配原型方案
python3 skills/artisan-web-design/scripts/design_engine.py --deal --kind saas-devtools

# 2. 初始化 DESIGN.md 和 PRODUCT.md 契约
python3 skills/artisan-web-design/scripts/design_engine.py --init-contracts --target .

# 3. 审计源代码中的 AI 套路与旧语法模式
python3 skills/artisan-web-design/scripts/design_engine.py --lint --target ./src

# 4. 生成、转换（.pptx）并审计原生 16:9（1920x1080）HTML 演示文稿
python3 skills/artisan-web-design/scripts/design_engine.py --root . --scaffold-slides --title "Architecture Deck" --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --convert-pptx deck.pptx --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --lint-slides slides.html

# 5. 按需加载指定参考指南
python3 skills/artisan-web-design/scripts/design_engine.py --guide --mode modern-web-platform
```

---

## 安装

```bash
./scripts/install-skill.sh --skill artisan-web-design --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
