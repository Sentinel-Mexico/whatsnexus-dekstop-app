# 数据库迁移治理器 (`db-migration-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![类别](https://img.shields.io/badge/%E7%B1%BB%E5%88%AB-arquitectura-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性数据库模式差异分析器、零停机（zero-downtime）DDL 安全防火墙与幂等可执行迁移编译器（`v1.1.0`），支持 **12 种 SQL 与 NoSQL 引擎**，并提供可选的 `id_strategy`、`delete_policy` 与 `tenancy_policy` 策略。

---

## 概述

`db-migration-governor` 在氛围编程（vibecoding）期间消除静默模式漂移、引发锁表的 DDL 错误以及遗漏迁移脚本的问题。它从 Prisma（`schema.prisma`）、Drizzle（`pgTable`/`mysqlTable`/`sqliteTable`）、Python ORM（SQLAlchemy/SQLModel/Django）以及原始 `.sql` 文件中提取表定义至 `.agent/db-schema-ledger.json`，审计 10 项确定性数据安全与零停机规则，并编译完整的 `UP` + `ROLLBACK` SQL 脚本，以便直接嵌入代理的最终响应中（`Clarity Override`）。

---

## 核心能力

- **多语言模式发现与 O(Delta) 差异分析（`--audit`）：** 解析 Prisma、Drizzle、Python ORM 和 SQL DDL 文件，避免淹没大语言模型上下文窗口。
- **强制交付可执行 SQL（`--compile-sql`）：** 在 `.agent/migrations/` 中生成带时间戳、幂等且事务性的 `UP` 和 `DOWN` SQL 脚本，并附带结构化的 `delivery_markdown`。
- **10 项零停机与数据安全防火墙：** 拦截未经批准的 `DROP`/`TRUNCATE`、硬编码数据库连接 URI、原始 SQL 字符串插值（`CWE-89`）、不带 `DEFAULT` 的 `ADD COLUMN ... NOT NULL`、明文 `password`/PII 列、缺失主键、不带 `WHERE` 的无界 `DELETE`/`UPDATE`、未建索引的外键、缺失软删除/租户过滤条件以及非并发索引创建。
- **已验证查询注册表（`--register-query`）：** 将参数化 SQL 查询模板存入 `.agent/db-schema-ledger.json`，同时拒绝字符串拼接插值查询。
- **24 小时自更新检查门禁：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与静默离线回退。

---

## 目录结构

```text
db-migration-governor/
├── SKILL.md                      # 规范技能契约与强制 SQL 交付规则
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门禁
│   └── db_migration_engine.py    # 多语言模式解析器、10 项规则审计器与 SQL 编译器
├── assets/                       # 本地更新缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # Expand-Backfill-Contract 指南与 10 项规则矩阵
```

---

## 使用方式与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/db-migration-governor/scripts/check_update.py --soft

# 1. 发现 ORM/SQL 模式、计算与账本的增量差异并执行 10 项安全规则审计
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# 2. 为检测到的变更编译幂等的 UP + ROLLBACK SQL
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"

# 3. 注册经验证的参数化查询并检查账本状态
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --register-query --id "fetch_active_tenant_users" \
  --sql "SELECT id, email, role FROM users WHERE tenant_id = $1 AND deleted_at IS NULL LIMIT 50;"
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --status
```

---

## 安装

```bash
./scripts/install-skill.sh --skill db-migration-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
