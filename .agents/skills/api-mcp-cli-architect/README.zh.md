# API、MCP 与 CLI 架构师 (`api-mcp-cli-architect`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![类别](https://img.shields.io/badge/%E7%B1%BB%E5%88%AB-arquitectura-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性多语言六边形传输架构师（`--lang python|ts|js|go|rust`）、安全优先脚手架生成器（`--scaffold-suite` / `--scaffold`）、21 项协议安全审计器、外部 `/llms.txt`/`.md` 文档路由器（`--reach-doc`）以及缺失 MCP 客户端发现引擎（`--check-mcp-reach`）（`v1.2.0`）。

---

## 概述

`api-mcp-cli-architect` 在氛围编程（vibecoding）期间防止端点碎片化、隐蔽的 MCP 投毒、不安全的 CLI 包装器以及原始 HTML 提示词注入泄漏。它从 `.agent/backend-ledger.json` 读取经验证的领域服务，在 `contracts.py` / `contracts.ts` 中集中管理安全不变量，对全部 3 种传输媒介进行审计（在 `.agent/interface-ledger.json` 中记录 `0–100` 风险评分），将外部文档净化并存入 `.agent/recovery-vault/`，并为缺失的能力生成预先加固的 `.mcp.json` 配置。

---

## 核心能力

- **统一六边形传输套件（`--scaffold-suite`）：** 生成与 `.agent/backend-ledger.json` 连接的高内聚 `contracts`、`api_router`、`mcp_server` 与 `cli_main` 模块（支持 Python 或 TypeScript）。
- **API、MCP 与 CLI 21 项安全护盾（`--audit`）：** 审计鉴权守卫、SSRF、RFC 9457 错误格式、MCP `stdio` 纯净度、AutoMalTool/RTL 投毒、`AML.T0086`、`CVE-2025-6514`、CLI 禁用 `shell=True`、`build_sanitized_env()`、`--dry-run`、`--timeout` 与 `--json`。
- **外部文档安全访问与净化（`--reach-doc`）：** 优先通过 `.md` 镜像和 `/llms.txt` 路由（内置 SSRF 检查并支持 `docs.bysentinel.dev` 的 `SENTINEL_ABCT_TOKEN`），剥离脚本、特殊 Unicode 字符及提示词注入，并将净化后的摘要保存至 `.agent/recovery-vault/`。
- **缺失 MCP 客户端发现（`--check-mcp-reach --intent`）：** 检查 `.mcp.json` 中的能力缺口（`browser-automation`、`live-docs`、`web-research`、`database`、`repository`、`observability`），并输出锁定版本且不含密钥的 `.mcp.json` 配置。
- **24 小时自更新检查门禁：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
api-mcp-cli-architect/
├── SKILL.md                      # 规范技能契约与传输不变量
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门禁
│   └── interface_engine.py       # 六边形脚手架生成器与 21 项规则安全审计器
├── assets/                       # 本地更新缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 六边形架构图与 21 项规则矩阵
```

---

## 使用方式与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/api-mcp-cli-architect/scripts/check_update.py --soft

# 1. 对 API、MCP（.mcp.json + 服务器）与 CLI 运行全量或增量 21 项规则审计
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit --mode delta
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --status

# 2. 生成统一的 4 文件六边形传输套件（Python 或 TypeScript）
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold-suite python --name "core-gateway" --output-dir src/interfaces

# 3. 生成单个加固适配器
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold mcp-ts --name "billing-mcp" --output src/interfaces/mcp_server.ts

# 4. 外部文档安全访问与缺失 MCP 客户端发现
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --reach-doc "https://docs.bysentinel.dev"
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --check-mcp-reach --intent "browser-automation"
```

---

## 安装

```bash
./scripts/install-skill.sh --skill api-mcp-cli-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
