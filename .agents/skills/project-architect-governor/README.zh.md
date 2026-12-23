# 通用项目架构师与 Grill-Me 治理器（`project-architect-governor`）

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

通用多设备项目架构师、多语言脚手架生成器以及系统化 `grill-me` 设计树访谈器（`v2.1.0`），由 `.agent/project-blueprint.json` 治理，完全保持对用户技术选型的中立性。

---

## 概述

`project-architect-governor` 在编写代码前通过 **代码库优先检查（Codebase-First）**（`--inspect`）和带有明确推荐答案的 **边界轮次（Frontier Rounds）**（`--grill-tree`）对架构决策进行压力测试，随后确定性地生成可定制的仓库结构，覆盖 6 种项目类型、5 种设备形态以及 3 种生命周期模式（`new`、`adaptation`、`integration`）。

---

## 核心能力

- **Grill-Me 边界协议：** 绝不询问代码库已能回答的问题（`--inspect`），按边界轮次遍历设计分支，区分 *grillable* 与 *ungrillable* 关注点，并将领域术语记录至 `GLOSSARY.md`。
- **6 种项目模板 + 5 种设备覆盖层：** 定义于 [`assets/repo-templates.json`](assets/repo-templates.json)，涵盖 `website`、`webapp`、`mobile_app`、`desktop_app`、`api_backend` 与 `hybrid_ecosystem`，以及 `phone`、`tablet`、`desktop`、`tv`（10-Foot D-Pad UI）和 `watch`（OLED 速览界面）。
- **动态生态握手：** 自动检测已安装的同级治理器，并在执行 `--scaffold` 时联动运行 `i18n-governor`（`/locale/`）与 `theme-style-governor`（`/<styles|themes>/` + 设备 CSS 覆盖层）。
- **Git 与架构体检（`--doctor`）：** 强制校验 `main` 与 `dev` 分支、必需目录 `/src/{img,video,audio,icons}/` 与 `/locale/`、根产物及 `.agent/project-blueprint.json`。
- **24 小时自更新检查门禁：** 包含 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
project-architect-governor/
├── SKILL.md                      # 规范的 Grill-Me 契约与脚手架工作流
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── architect_engine.py       # 检查器、Grill-Tree、脚手架与 Doctor 引擎
│   └── check_update.py           # 24 小时缓存更新检查门禁
├── assets/
│   └── repo-templates.json       # 6 种项目模板、5 种设备覆盖层与 grill 分支
└── references/
    └── REFERENCE.md              # 多设备目录树与设备形态矩阵
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/project-architect-governor/scripts/check_update.py

# 1. 代码库优先检查工作区及已安装的治理器
python3 skills/project-architect-governor/scripts/architect_engine.py --inspect

# 2. 为指定项目类型与设备生成动态 Grill-Me 边界问题
python3 skills/project-architect-governor/scripts/architect_engine.py --grill-tree \
  --mode new --type webapp --devices "phone,tablet,desktop,tv,watch"

# 3. 生成脚手架模板 + 设备覆盖层 + i18n/theme-style 治理器握手
python3 skills/project-architect-governor/scripts/architect_engine.py --scaffold \
  --mode new --type webapp --devices "desktop,phone" --primary-lang es --target-langs "en,pt"

# 4. 依据 .agent/project-blueprint.json 审计仓库结构合规性
python3 skills/project-architect-governor/scripts/architect_engine.py --doctor
```

---

## 安装

```bash
./scripts/install-skill.sh --skill project-architect-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
