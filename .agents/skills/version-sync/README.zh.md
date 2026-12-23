# 通用版本同步器（`version-sync`）

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-automatizacion-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

通用多语言版本同步器与漂移（*drift*）审计器（`v2.1.0`），联动 `.agent/semver-ledger.json`、`pubspec.yaml`、`pyproject.toml`、`Cargo.toml`、`composer.json` 和 `version.txt`，同时保护变更日志和锁文件。

---

## 概述

`version-sync` 确保发布版本号在纯文本版本文件（`version.txt`、`VERSION`）、多语言清单文件（`package.json`、`pyproject.toml`、`Cargo.toml`、`composer.json`）、前端 UI 组件、运行时代码常量以及 README 徽章之间保持完全一致。历史发布说明和包锁文件会自动受到保护，防止意外修改。

---

## 核心能力

- **台账感知双向解析：** 直接从 `.agent/semver-ledger.json` 读取 `base_version` 和 `new_version`（或接收显式的 `--from-version` / `--to-version` 参数）。
- **无感知目标发现（`--discover`）：** 跨清单文件、代码常量和徽章构建并维护 [`assets/version-manifest.json`](assets/version-manifest.json)。
- **受保护文件屏蔽：** 自动排除 `CHANGELOG*.md`、`changelog*.md`、锁文件及二进制产物；除非传入 `--include-skills`，否则隔离保护 `skills/`。
- **漂移校验与原子回滚（`--verify`、`--rollback`）：** 确认零残留旧版本字符串，或以确定性方式恢复至干净的先前状态。
- **24 小时自更新闸门：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
version-sync/
├── SKILL.md                      # 规范技能契约与屏蔽策略
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查闸门
│   └── sync_version.py           # 发现、传播、校验与回滚引擎
├── assets/
│   └── version-manifest.json     # 已发现并跟踪的版本位置清单
└── references/
    └── REFERENCE.md              # 技术参考与排除规则
```

---

## 使用与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/version-sync/scripts/check_update.py

# 1. 发现仓库中可跟踪的版本目标
python3 skills/version-sync/scripts/sync_version.py --discover

# 2. 从 .agent/semver-ledger.json 传播新的 SemVer 版本
python3 skills/version-sync/scripts/sync_version.py --sync

# 3. 审计跟踪文件中的零版本漂移
python3 skills/version-sync/scripts/sync_version.py --verify

# 4. 如有需要，将已同步文件回滚至 base_version
python3 skills/version-sync/scripts/sync_version.py --rollback
```

---

## 安装

```bash
./scripts/install-skill.sh --skill version-sync --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
