# 后端核心治理器 (`backend-core-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![类别](https://img.shields.io/badge/%E7%B1%BB%E5%88%AB-arquitectura-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性多语言后端核心治理器（支持 16 种以上语言），可通过 `--arch-style` 选择架构风格（`hexagonal`、`clean`、`mvc`、`serverless`、`minimal-script` 等），确保环境变量契约一致并治理领域服务（`v1.1.0`），同时导出 `.agent/backend-ledger.json`。

---

## 概述

`backend-core-governor` 在高速氛围编程（vibecoding）期间加固后端系统的内部核心。在外部 REST/GraphQL、MCP 或 CLI 协议层封装业务逻辑之前，它会验证环境变量与 `.env.example` 的 100% 一致性，拦截使用前端公开前缀的服务端密钥，清除生产服务中的临时 Mock 桩代码，检查 SQL/ORM 迁移与错误弹性，并导出经过验证的 `handshake_catalog`。

---

## 核心能力

- **环境变量契约一致性与客户端边界检查（`--audit-env`、`--sync-env-example`）：** 提取 Python、JS/TS、Go、Rust、PHP 和 Shell 中的环境变量读取，标记缺失声明，拦截带有 `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_`/`REACT_APP_` 前缀的服务端密钥，并在 `.env.example` 中生成安全的占位符。
- **反 Mock 漂移治理（`--audit-mocks`）：** 标记测试目录之外的生产服务中硬编码的 `mock*`/`fake*` 集合、残留的数据库桩注释以及模拟延迟休眠。
- **数据层与迁移安全（`--audit-data`）：** 盘点 Prisma、SQLAlchemy/Django/SQLModel、Drizzle 和 SQL DDL 实体，同时检测无保护的 `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` 语句及静默吞错块（`except: pass` / `catch {}`）。
- **服务弹性检查（`--audit`）：** 使用 Python AST 分析捕获缺少显式 `timeout=` 参数的出站 HTTP 调用（`requests`、`httpx`、`urlopen`）。
- **下游握手账本（`.agent/backend-ledger.json`）：** 为 API、MCP 和 CLI 构建器发布经验证的 `env_contracts`、`data_models` 和 `domain_services`。
- **24 小时自更新检查门禁：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
backend-core-governor/
├── SKILL.md                      # 规范技能契约与 5 项不变量
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── backend_engine.py         # 环境变量一致性、反 Mock、数据层与握手引擎
│   └── check_update.py           # 24 小时缓存更新检查门禁
├── assets/                       # 本地更新缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 架构分层说明、规则表与握手 Schema
```

---

## 使用方式与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/backend-core-governor/scripts/check_update.py --soft

# 1. 运行全量或增量后端核心审计并导出 .agent/backend-ledger.json
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta

# 2. 运行定向审计或安全同步 .env.example 中缺失的键
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-env
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-mocks
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-data
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example

# 3. 查看后端门禁状态与握手计数
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --status
```

---

## 安装

```bash
./scripts/install-skill.sh --skill backend-core-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
