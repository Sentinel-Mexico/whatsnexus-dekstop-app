# 多语言 SemVer 治理器 (`semver-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

多语言语义化版本控制（**SemVer 2.0.0**）与发布生命周期治理器（`v2.1.0`），提供确定性 `git diff` 影响分析、不强制依赖 `package.json` 的台账/多语言清单回退机制，以及 `1.0.0` 之后正式里程碑门控。

---

## 概述

`semver-governor` 自动管理 `package.json`、`pyproject.toml`、`Cargo.toml`、`composer.json` 和 `version.txt` 中的语义化版本号。它通过启发式规则评估变更影响（`--analyze-impact`），将活动周期元数据持久化在 `.agent/semver-ledger.json` 中以防止单次任务内重复递增版本号，支持 `alpha`/`beta`/`rc` 预发布标识与构建元数据，并与 `version-sync` 和 `git-push-governor` 直接联动。

---

## 核心能力

- **确定性 Diff 影响分析器（`--analyze-impact`）：** 根据仓库中已暂存和未暂存的变更推荐 `major`、`minor` 或 `patch` 版本递增。
- **防膨胀周期台账：** 在 `.agent/semver-ledger.json` 中记录 `base_version` 和 `new_version`，使迭代修复能够清晰地重新归类（`--reclassify`）或回滚（`--rollback`），避免版本号虚高。
- **`1.0.0` 之后生产里程碑强制晋级：** 支持通过 `--finalize` 将 `1.0.0` 之前或预发布产物晋升为规范的生产正式版本。
- **多语言清单自动发现（`--init-manifest`、`--bump`）：** 原生同步多语言生态清单文件与纯文本 `version.txt` 中的版本字符串。
- **24 小时自检更新门控：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
semver-governor/
├── SKILL.md                      # 规范技能契约与 SemVer 规则
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门控
│   └── semver_bump.py            # 多语言 SemVer 递增、影响分析与台账引擎
└── references/
    └── REFERENCE.md              # SemVer 2.0.0 规范与台账契约
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（第 0 阶段）
python3 skills/semver-governor/scripts/check_update.py

# 1. 检查当前清单文件与活动 SemVer 台账
python3 skills/semver-governor/scripts/semver_bump.py --status

# 2. 启发式分析 git diff 影响范围
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact

# 3. 执行 SemVer 版本递增（patch | minor | major | prerelease）
python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reason "新增功能模块"

# 4. 如有需要，对当前活动周期重新归类或回滚
python3 skills/semver-governor/scripts/semver_bump.py --reclassify --bump major --reason "破坏性 API 变更"
python3 skills/semver-governor/scripts/semver_bump.py --rollback
```

---

## 安装

```bash
./scripts/install-skill.sh --skill semver-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
