# Git Push 与双变更日志治理器（`git-push-governor`）

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

交互式 Git push 编排器与不区分大小写的双变更日志同步器（`v2.1.0`），原生集成 `semver-governor`（`.agent/semver-ledger.json`）与 `version-sync`。

---

## 概述

`git-push-governor` 严格在已完成的任务周期结束时运行，用于检查本地和远程 Git 分支（`--discover`），与用户确认目标去向（`dev`、`main`、`both`、指定分支或 `none`），按照 Keep a Changelog 规范幂等地更新 `changelog.md` 和/或 `changelog-dev.md`，执行推送前同步钩子，创建原子发布提交，推送至远程仓库，并关闭当前活跃的 SemVer 周期。

---

## 核心能力

- **分支与账本发现（`--discover`）：** 报告工作区变更、可用本地分支、当前活跃分支、远程仓库名称以及 `.agent/semver-ledger.json` 周期元数据。
- **幂等双变更日志同步（`--sync-changelog`）：** 更新 `changelog.md`（`main`）和/或 `changelog-dev.md`（`dev`），避免重复生成 `## [version]` 标题。
- **治理器推送前钩子（`--execute`）：** 在暂存与提交前自动调用 `version-sync` 与仓库索引钩子。
- **多分支安全推送：** 支持单分支推送（`dev` 或 `main`）、双分支同步推送（`both`）或仅本地取消（`none`）。
- **24 小时自更新检查门禁：** 包含 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
git-push-governor/
├── SKILL.md                      # 规范的技能契约与激活门禁
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门禁
│   └── push_governor.py          # 确定性分支、变更日志与推送引擎
└── references/
    └── REFERENCE.md              # 技术参考与变更日志格式规则
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/git-push-governor/scripts/check_update.py

# 1. 发现分支、工作区变更及 SemVer 账本状态
python3 skills/git-push-governor/scripts/push_governor.py --discover

# 2. 仅在本地更新变更日志文件，不提交也不推送
python3 skills/git-push-governor/scripts/push_governor.py --sync-changelog main

# 3. 执行原子变更日志同步、钩子、提交与推送
python3 skills/git-push-governor/scripts/push_governor.py --execute main
python3 skills/git-push-governor/scripts/push_governor.py --execute both
python3 skills/git-push-governor/scripts/push_governor.py --execute none
```

---

## 安装

```bash
./scripts/install-skill.sh --skill git-push-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
