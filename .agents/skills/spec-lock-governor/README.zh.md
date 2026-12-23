# 契约锁定与规格治理器 (`spec-lock-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性功能冻结器、AST/多语言契约不变量锁定器、架构决策记录（ADR）及跨会话上下文交接编译器（`v1.1.0`），防止 vibecoding 工作流中的会话失忆与静默回归。

---

## 概述

`spec-lock-governor` 将用户已批准的模块和架构决策冻结在 `.agent/spec-locks.json` 中。在 `interface` 锁定模式下，智能体可以重构内部实现或新增能力，但严禁破坏已锁定的函数签名、路由、CLI 标志或正则不变量。借助 `--record-adr` 与 `--compile-handoff`，团队还可持久化在 `--pre-flight` 阶段自动呈现的 `ACCEPTED`/`SUPERSEDED` ADR，并生成跨 AI 编程运行时通用的超紧凑 `.agent/CONTEXT_HANDOFF.md`（<250 tokens）。

---

## 核心能力

- **接口与严格契约冻结（`--lock --mode interface|strict`）：** 提取公共 AST 签名（Python、TS/JS、Go、Rust、Shell）、JSON 键、HTTP 端点与 CLI `--flags` 或 SHA-256 哈希。
- **架构决策记录（`--record-adr`、`--list-adrs`、`--supersede-adr`）：** 在 `.agent/spec-locks.json` 中持久化 `ADR-NNN` 条目，并在 `--pre-flight` 时自动呈递匹配的 `ACCEPTED` ADR。
- **跨会话上下文交接（`--compile-handoff`）：** 从 Git 状态、ADR、锁定状态及关联 `.agent/*.json` 门控编译生成 `.agent/CONTEXT_HANDOFF.md`（<250 tokens）。
- **正则语义不变量（`--must-contain`、`--must-not-contain`）与控制面护盾（`--shield-control-plane`）：** 保护关键代码模式以及 `AGENTS.md`/`CLAUDE.md`/`catalog.schema.json`。
- **编辑前预检提示与编辑后门控（`--pre-flight`、`--verify`）：** 交叉检索 `.agent/topology-index.json` 中的 1 跳依赖项并在发布前拦截回归。
- **人工门控演进（`--refresh-lock`、`--unlock`）与 24 小时更新检查（`scripts/check_update.py`）。**

---

## 目录结构

```text
spec-lock-governor/
├── SKILL.md                      # 规范技能契约与人工解锁规则
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门控
│   └── spec_lock_engine.py       # 契约锁定器、AST 校验器与控制面护盾
├── assets/                       # 本地更新缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 签名兼容性规则与错误码目录
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（第 0 阶段）
python3 skills/spec-lock-governor/scripts/check_update.py --soft

# 1. 保护仓库控制面文件并冻结功能契约
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --shield-control-plane
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . \
  --lock --feature "core-engine" --mode interface --files src/service.py --must-contain "@require_auth"

# 2. 编辑前检查当前激活的锁定约束
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --pre-flight src/service.py

# 3. 校验工作区是否符合所有激活的锁定并检查台账状态
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --verify
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --status

# 4. 仅在用户明确授权后更新或释放锁定
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --refresh-lock "core-engine" --reason "已批准的参数更新"
```

---

## 安装

```bash
./scripts/install-skill.sh --skill spec-lock-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
