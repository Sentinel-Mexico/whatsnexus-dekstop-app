# Polyglot SemVer Governor (`semver-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Polyglot Semantic Versioning (**SemVer 2.0.0**) and release lifecycle governor (`v2.1.0`) with deterministic `git diff` impact analysis, ledger/polyglot fallback without forcing `package.json`, and post-1.0.0 milestone enforcement.

---

## Overview

`semver-governor` automates semantic version management across `package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`, and `version.txt`. It evaluates change impact heuristically (`--analyze-impact`), persists active cycle metadata in `.agent/semver-ledger.json` to prevent double-bumping during a single task, supports `alpha`/`beta`/`rc` pre-releases and build metadata, and integrates directly with `version-sync` and `git-push-governor`.

---

## Key Capabilities

- **Deterministic Diff Impact Analyzer (`--analyze-impact`):** Recommends `major`, `minor`, or `patch` bumps from staged/unstaged repository changes.
- **Anti-Inflation Cycle Ledger:** Records `base_version` and `new_version` in `.agent/semver-ledger.json` so iterative fixes reclassify (`--reclassify`) or roll back (`--rollback`) cleanly instead of inflating versions.
- **Post-1.0.0 Production Milestone Enforcement:** Supports graduating pre-1.0.0/pre-release artifacts to clean production releases via `--finalize`.
- **Polyglot Manifest Discovery (`--init-manifest`, `--bump`):** Synchronizes version strings natively across multi-language manifests and plaintext `version.txt`.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
semver-governor/
├── SKILL.md                      # Canonical skill contract & SemVer rules
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── semver_bump.py            # Polyglot SemVer bump, impact & ledger engine
└── references/
    └── REFERENCE.md              # SemVer 2.0.0 specification & ledger contract
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/semver-governor/scripts/check_update.py

# 1. Inspect current manifests & active SemVer ledger
python3 skills/semver-governor/scripts/semver_bump.py --status

# 2. Analyze git diff impact heuristically
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact

# 3. Execute a SemVer bump (patch | minor | major | prerelease)
python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reason "Add new feature module"

# 4. Reclassify or roll back the active cycle if needed
python3 skills/semver-governor/scripts/semver_bump.py --reclassify --bump major --reason "Breaking API change"
python3 skills/semver-governor/scripts/semver_bump.py --rollback
```

---

## Installation

```bash
./scripts/install-skill.sh --skill semver-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
