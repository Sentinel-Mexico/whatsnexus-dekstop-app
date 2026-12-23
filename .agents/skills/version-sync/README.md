# Universal Version Synchronizer (`version-sync`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-automatizacion-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Universal polyglot version synchronizer and drift auditor (`v2.1.0`) linked to `.agent/semver-ledger.json`, `pubspec.yaml`, `pyproject.toml`, `Cargo.toml`, `composer.json`, and `version.txt` while shielding changelogs and lockfiles.

---

## Overview

`version-sync` ensures a release version lives consistently across plaintext version files (`version.txt`, `VERSION`), polyglot manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`), frontend UI components, runtime code constants, and README badges. Historical release notes and package lockfiles are automatically shielded against unintended mutations.

---

## Key Capabilities

- **Ledger-Aware Dual Resolution:** Reads both `base_version` and `new_version` directly from `.agent/semver-ledger.json` (or accepts explicit `--from-version` / `--to-version` flags).
- **Agnostic Target Discovery (`--discover`):** Builds and maintains [`assets/version-manifest.json`](assets/version-manifest.json) across manifests, code constants, and badges.
- **Protected-File Shielding:** Automatically excludes `CHANGELOG*.md`, `changelog*.md`, lockfiles, and binary artifacts; isolates `skills/` unless `--include-skills` is passed.
- **Drift Verification & Atomic Rollback (`--verify`, `--rollback`):** Confirms zero leftover outdated version strings or restores clean prior state deterministically.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
version-sync/
├── SKILL.md                      # Canonical skill contract & shielding policy
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── sync_version.py           # Discovery, propagation, verification & rollback engine
├── assets/
│   └── version-manifest.json     # Discovered tracked version locations
└── references/
    └── REFERENCE.md              # Technical reference & exclusion rules
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/version-sync/scripts/check_update.py

# 1. Discover tracked version targets in the repository
python3 skills/version-sync/scripts/sync_version.py --discover

# 2. Propagate the new SemVer version from .agent/semver-ledger.json
python3 skills/version-sync/scripts/sync_version.py --sync

# 3. Audit zero version drift across tracked files
python3 skills/version-sync/scripts/sync_version.py --verify

# 4. Roll back synchronized files to base_version if needed
python3 skills/version-sync/scripts/sync_version.py --rollback
```

---

## Installation

```bash
./scripts/install-skill.sh --skill version-sync --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
