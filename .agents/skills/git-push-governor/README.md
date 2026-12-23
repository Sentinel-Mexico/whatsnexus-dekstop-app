# Git Push & Dual-Changelog Governor (`git-push-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Interactive Git push orchestrator and case-insensitive dual-changelog synchronizer (`v2.1.0`) integrated natively with `semver-governor` (`.agent/semver-ledger.json`) and `version-sync`.

---

## Overview

`git-push-governor` runs strictly at the conclusion of a completed task cycle to inspect local and remote Git branches (`--discover`), confirm the target destination (`dev`, `main`, `both`, a specific branch, or `none`) with the user, idempotently update `changelog.md` and/or `changelog-dev.md` under Keep a Changelog, execute pre-push synchronization hooks, create the atomic release commit, push to remote, and close the active SemVer cycle.

---

## Key Capabilities

- **Branch & Ledger Discovery (`--discover`):** Reports working-tree deltas, available local branches, active branch, remote names, and `.agent/semver-ledger.json` cycle metadata.
- **Idempotent Dual-Changelog Sync (`--sync-changelog`):** Updates `changelog.md` (`main`) and/or `changelog-dev.md` (`dev`) without duplicating `## [version]` headings.
- **Pre-Push Governor Hooks (`--execute`):** Automatically invokes `version-sync` and repository indexing hooks before staging and committing.
- **Multi-Branch Safe Push:** Handles single-branch pushes (`dev` or `main`), dual synchronized pushes (`both`), or local-only cancellation (`none`).
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
git-push-governor/
├── SKILL.md                      # Canonical skill contract & activation gate
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── push_governor.py          # Deterministic branch, changelog & push engine
└── references/
    └── REFERENCE.md              # Technical reference & changelog format rules
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/git-push-governor/scripts/check_update.py

# 1. Discover branches, working tree deltas & SemVer ledger state
python3 skills/git-push-governor/scripts/push_governor.py --discover

# 2. Update changelog files locally without committing or pushing
python3 skills/git-push-governor/scripts/push_governor.py --sync-changelog main

# 3. Execute atomic changelog sync, hooks, commit & push
python3 skills/git-push-governor/scripts/push_governor.py --execute main
python3 skills/git-push-governor/scripts/push_governor.py --execute both
python3 skills/git-push-governor/scripts/push_governor.py --execute none
```

---

## Installation

```bash
./scripts/install-skill.sh --skill git-push-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
