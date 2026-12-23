# 通用多语言 README 生成器（`readme-generator`）

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-documentacion-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

生产级多语言 `README.md` 生成器，从 `.agent/project-blueprint.json`、`LICENSE` 及项目清单中动态解析品牌、作者与许可证信息（`v2.1.0`）。

---

## 概述

`readme-generator` 从仓库提取真实遥测数据——包括项目清单、`.agent/semver-ledger.json`、`skills/` 目录、`/locale/` 词典、`.env.example` 键名及视觉资源——同时在单次批量交互中询问目标语言（`英语`、`西班牙语`或`双语镜像`）及可选模块，保留自定义 `SENTINEL:CUSTOM` 区块，遵循每 5 次变更日志的更新节奏，并校验零失效相对链接。

---

## 核心能力

- **批量语言与模块选择门禁（`--inspect`）：** 支持用户选择英文主文档 + 西班牙语镜像（`双语镜像`）、仅西班牙语或仅英语，以及 3 个可选模块（对比表、架构与安全 Mermaid 图表、仓库结构）。
- **版本号递增隔离门禁：** 当变更仅涉及版本号更新时，确定性返回 `reason: "version_bump_only"`，并严格委派给 `version-sync` 处理。
- **5 次变更节奏与计数器重置（`--reset-counter`）：** 通过 [`assets/readme-state.json`](assets/readme-state.json) 追踪变更日志累计次数，确保 README 每 5 个版本自动保持最新。
- **自定义区块保留：** 保护由 `<!-- SENTINEL:CUSTOM:START -->` 和 `<!-- SENTINEL:CUSTOM:END -->` 界定的人工编写区块。
- **写入后链接与占位符审计器（`--verify`）：** 校验本地文件链接，并拦截未解析的占位符标记或空模板。
- **24 小时自更新检查门禁：** 包含 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
readme-generator/
├── SKILL.md                      # 规范的技能契约与批量提示协议
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门禁
│   └── readme_engine.py          # 多语言元数据提取器、节奏门禁与链接审计器
├── assets/
│   └── readme-state.json         # 变更日志节奏追踪状态
└── references/
    └── REFERENCE.md              # 章节蓝图、徽章目录与校验规则
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/readme-generator/scripts/check_update.py

# 1. 检查项目遥测、变更日志节奏及激活原因
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# 2. 审计生成的 README.md 或其镜像中的失效链接与占位符
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.es.md

# 3. 更新文档后重置 5 次变更节奏计数器
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter
```

---

## 安装

```bash
./scripts/install-skill.sh --skill readme-generator --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
