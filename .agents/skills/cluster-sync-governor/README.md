# Cluster Sync Governor (`cluster-sync-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Cluster catalog reconciliation, bilingual EN/ES doc parity auditor, and semantic trigger-collision auditor (`v1.1.0`) keeping `skills/*/SKILL.md`, `scripts/check_update.py`, `catalog.json`, and all READMEs synchronized across all cluster skills.

---

## Key Capabilities

- **Catalog Version Reconciliation (`--reconcile-catalog --auto-fix`):** Audits and repairs per-skill version drift between `SKILL.md`, `check_update.py`, and `catalog.json`.
- **Bilingual Documentation Parity (`--verify-bilingual-docs`):** Validates EN/ES README table rows, cluster/skill badges, language switchers, and localized links.
- **Semantic Trigger Collision Audit (`--audit-triggers`):** Measures pairwise Jaccard overlap across all skill `description` fields and flags conflicting triggers before release.
- **Zero External Dependencies:** Runs strictly on Python 3.10+ standard library.

---

## Usage

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
