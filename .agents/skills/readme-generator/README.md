# Universal Polyglot README Generator (`readme-generator`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-documentacion-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Production-grade polyglot `README.md` generator resolving brand, author, and license dynamically from `.agent/project-blueprint.json`, `LICENSE`, and project manifests (`v2.1.0`).

---

## Overview

`readme-generator` extracts real telemetry from the repository—manifests, `.agent/semver-ledger.json`, `skills/` catalogs, `/locale/` dictionaries, `.env.example` keys, and visual assets—while prompting once in a batch for target language (`English`, `Spanish`, or `Bilingual Mirror`) and optional modules, preserving custom `SENTINEL:CUSTOM` blocks, respecting the 5-changelog update cadence, and verifying zero broken relative links.

---

## Key Capabilities

- **Batch Language & Module Gate (`--inspect`):** Lets users choose English primary + Spanish mirror (`Bilingual Mirror`), Spanish-only, or English-only alongside 3 optional modules (Comparison Table, Architecture & Security Mermaid Diagram, Repository Structure).
- **Version-Bump Isolation Gate:** Deterministically returns `reason: "version_bump_only"` when a diff only updates version numbers, delegating strictly to `version-sync`.
- **5-Change Cadence & Counter Reset (`--reset-counter`):** Tracks changelog accumulation via [`assets/readme-state.json`](assets/readme-state.json) so READMEs stay fresh automatically every 5 releases.
- **Custom Block Preservation:** Safeguards human-authored blocks delimited by `<!-- SENTINEL:CUSTOM:START -->` and `<!-- SENTINEL:CUSTOM:END -->`.
- **Post-Write Link & Placeholder Auditor (`--verify`):** Validates local file links and blocks unresolved placeholder tokens or empty templates.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
readme-generator/
├── SKILL.md                      # Canonical skill contract & batch prompt protocol
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── readme_engine.py          # Polyglot metadata extractor, cadence gate & link auditor
├── assets/
│   └── readme-state.json         # Changelog cadence tracking state
└── references/
    └── REFERENCE.md              # Section blueprint, badge catalog & verification rules
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/readme-generator/scripts/check_update.py

# 1. Inspect project telemetry, changelog cadence & activation reason
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# 2. Audit generated README.md or mirror for broken links & placeholders
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.es.md

# 3. Reset the 5-change cadence counter after updating documentation
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter
```

---

## Installation

```bash
./scripts/install-skill.sh --skill readme-generator --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
