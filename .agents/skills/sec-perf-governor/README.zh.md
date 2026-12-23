# 安全与性能治理器 (`sec-perf-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-seguridad-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性安全审计器、对抗式漏洞验证器与运行时性能治理器（`v1.0.0`），在 `.agent/sec-perf-ledger.json` 中提供增量覆盖率追踪，并在应用任何补丁前强制执行人工审批门控。

---

## 概述

`sec-perf-governor` 将面向 10 类 OWASP、CWE、AI/LLM 及资源耗尽问题的增量覆盖率驱动安全狩猎与严格的对抗式验证结合在一起。未变更文件直接复用其 16 位 SHA-256 `node_sig` 覆盖记录，已证伪的误报通过 `rejected_fingerprints` 加以抑制，未决线索保持 `needs_validation` 状态而不夸大严重级别，且在获得明确人工授权之前禁止任何源码修改，同时完整保留视觉与 UX 工艺。

---

## 核心能力

- **增量差量与全量扫描（`--scan --mode delta|full`）：** 映射信任边界（`HTTP_ENDPOINT`、`CLI_OR_ARGV_INPUT`、`WEBHOOK_OR_RPC`、`AI_LLM_BOUNDARY`、`FILE_OR_STORAGE_INGEST`），并扫描 `.agent/topology-index.json` 中的已修改文件及其 1 跳依赖项。
- **10 类安全与性能狩猎规则：** 检测 SQLi（`CWE-89`）、命令/代码注入（`CWE-78/94`）、XSS（`CWE-79`）、不安全反序列化（`CWE-502`）、AI/LLM 执行汇点（`CWE-94`）、高熵密钥泄露（`CWE-798`）、CORS/TLS 绕过（`CWE-942`）、Prototype Pollution（`CWE-1321`）、同步阻塞 I/O、N+1 循环（基于 Python AST）、高频定时器、ReDoS（`CWE-1333`）以及无界查询。
- **三态对抗式裁定（`--record-verdict`）：** 强制执行 `confirmed`（附带 `source -> sink` 追踪与严重级别）、`needs_validation`（附带 `unresolved_fact` 且严重级别为 `null`）或 `rejected`（按指纹归档）。
- **台账模式完整性门控与中立报告（`--validate-ledger`、`--export-report`）：** 校验 `.agent/sec-perf-ledger.json` 不变量并导出 `.agent/SEC_PERF_REPORT.md`。
- **UX 保护与人工审批门控：** 在审计期间禁止自动打补丁，并保护由 `artisan-web-design` 与 `theme-style-governor` 管理的设计令牌和动画效果。
- **24 小时自检更新门控：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
sec-perf-governor/
├── SKILL.md                      # 规范技能契约与人工审批门控
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门控
│   └── sec_perf_engine.py        # 增量扫描器、AST/正则狩猎器与台账校验器
├── assets/                       # 本地更新缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 10 类狩猎规则分类与 UX 保护规范
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（第 0 阶段）
python3 skills/sec-perf-governor/scripts/check_update.py --soft

# 1. 运行增量扫描（用于 vibecoding 的 delta 模式或全量仓库审计）
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full

# 2. 为候选发现项记录对抗式裁定
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH --trace "input -> sink"

# 3. 校验台账完整性、检查门控状态并导出 Markdown 报告
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --status
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --export-report
```

---

## 安装

```bash
./scripts/install-skill.sh --skill sec-perf-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
