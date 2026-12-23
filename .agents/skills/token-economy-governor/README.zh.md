# Token 经济治理器（`token-economy-governor`）

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

双向输入与输出 Token 预算治理器（`v1.4.0`），基于增量拓扑索引、带外科手术式切片的持久化 AST 符号台账 CodeLedger（`--codeledger-sync`、`--inspect-ledger`、`--read-symbol`）、SHA-256 隔离脚本委派（`--register-script` / `--delegate-script`）、可恢复日志摘要、去冗（*unslop*）收尾以及加密交接/恢复（`--handoff` / `--resume`）。

---

## 概述

`token-economy-governor` 消除盲目的全库扫描、冗余的文件重读、配额耗尽导致的会话丢失以及冗长的对话废话。借助 `economy_engine.py`，它以 $O(\Delta)$ 复杂度局部更新 `.agent/TOPOLOGY_MATRIX.md`，在 `.agent/session-codeledger.json` 中跟踪会话读写（`--record-touch` / `--session-ledger`），将重复性重构委派至 `.agent/auto-scripts/`（`--delegate-script`），编译已脱敏密钥的 `.agent/HANDOFF.md` 并在恢复时校验 `tree_sig`（`--handoff` / `--resume`），归档冗长日志（`--exec-digest` / `--restore`），并强制执行 *unslop* 回合摘要（`--turn-summary` / `--profile`）。

---

## 核心能力

- **增量拓扑思维导图（`--ensure`、`--sync`）：** 通过快速内容/树签名检测变更文件，并以 $O(\Delta)$ 更新跨文件符号依赖图谱。
- **定向子图查询（`--query`）：** 在编辑目标文件前，仅按受控 `--depth` 提取其直接调用方与被调用方依赖。
- **持久化 AST CodeLedger 与外科手术式符号切片（`--codeledger-sync`、`--inspect-ledger`、`--read-symbol`）：** 在 `.agent/codeledger.json` 中持久化 SHA-256 `node_sig`、当前 `git diff` 块以及 AST/多语言符号行号映射（`L_start-L_end`），让智能体按单个函数或类精确提取代码，无需重读整个文件。
- **跨智能体交接与加密恢复（`--handoff`、`--resume`）：** 将 L1/L2/L3 状态编译为 `<300` Token 的 `.agent/HANDOFF.md` + `.agent/handoff-state.json`（自动脱敏凭据与 ABCT 令牌），并在下次会话启动时校验 `tree_sig`。
- **隔离签名本地脚本委派（`--list-scripts`、`--register-script`、`--delegate-script`）：** 审计 AST/词法安全规则（拦截网络外传、自投毒横幅、`shell=True`、`eval` 及控制平面篡改），在 `.agent/auto-scripts-registry.json` 中对脚本进行 SHA-256 签名，剥离环境变量中的敏感信息，并返回 `<120` Token 的干净输出。
- **去冗（*Unslop*）回合收尾与配置文件（`--turn-summary`、`--profile`）：** 输出紧凑的 `git diff --stat` JSON 裁决，同时完整保留 `db-migration-governor` 的 SQL 代码块与 `sec-perf-governor` 的审批表（`Clarity Override`）。
- **可恢复命令摘要库（`--exec-digest`、`--restore`）与文档压缩（`--shrink-doc`）：** 在磁盘上完整保存冗长日志的同时压缩 Markdown 契约文档。
- **24 小时自更新闸门：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
token-economy-governor/
├── SKILL.md                      # 规范技能契约与双向 unslop 规则
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查闸门
│   └── economy_engine.py         # 增量 DSM 拓扑、CodeLedger、委派与摘要库引擎
├── assets/                       # 本地缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 拓扑架构、摘要库协议与输出配置文件
```

---

## 使用与 CLI 命令

```bash
# 0. 检查技能更新
python3 skills/token-economy-governor/scripts/check_update.py --soft

# 1. 初始化或增量同步仓库拓扑导图
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync

# 2. 同步 CodeLedger、检查未修改条目并切片单个符号
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger src/app.py
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --read-symbol src/app.py:verify_token

# 3. 列出、隔离注册并委派批处理脚本，同时生成 unslop 回合摘要
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --register-script .agent/auto-scripts/batch_rename.py --desc "批量重命名"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --delegate-script batch_rename.py --script-args "--dry-run"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary

# 4. 编译配额/上下文交接并加密恢复会话
python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
  --handoff --goal "迁移认证中间件" --completed "步骤 1" --in-progress "步骤 2" --next "验证"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
```

---

## 安装

```bash
./scripts/install-skill.sh --skill token-economy-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
