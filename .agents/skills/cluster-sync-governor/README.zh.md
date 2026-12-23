# 集群同步治理器 (`cluster-sync-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![类别](https://img.shields.io/badge/%E7%B1%BB%E5%88%AB-gobernanza-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

集群目录对账器、EN/ES 双语文档一致性审计器以及语义触发冲突审计器（`v1.1.0`），确保所有集群技能中的 `skills/*/SKILL.md`、`scripts/check_update.py`、`catalog.json` 及全部 README 保持同步。

---

## 核心能力

- **目录版本对账（`--reconcile-catalog --auto-fix`）：** 审计并自动修复 `SKILL.md`、`check_update.py` 与 `catalog.json` 之间各技能的版本漂移。
- **双语文档一致性校验（`--verify-bilingual-docs`）：** 验证 EN/ES README 表格行、集群与技能徽章、语言切换栏及本地化链接。
- **语义触发冲突审计（`--audit-triggers`）：** 计算所有技能 `description` 字段之间的两两 Jaccard 重叠度，在发布前标记存在冲突的触发词。
- **零外部依赖：** 完全基于 Python 3.10+ 标准库运行。

---

## 使用方式

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约 (`SKILL.md`)](SKILL.md)
