# Universal Project Architect & Grill-Me Governor (`project-architect-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Universal multi-device project architect, polyglot scaffolder, and systematic `grill-me` design-tree interviewer (`v2.1.0`) governed by `.agent/project-blueprint.json` with full User-Choice Agnosticism.

---

## Overview

`project-architect-governor` stress-tests architecture decisions before writing code using **Codebase-First inspection** (`--inspect`) and **Frontier Rounds** (`--grill-tree`) with opinionated Recommended Answers, then deterministically scaffolds tailorable repository structures across 6 project types, 5 device form-factors, and 3 lifecycle modes (`new`, `adaptation`, `integration`).

---

## Key Capabilities

- **Grill-Me Frontier Protocol:** Never asks questions the repo can already answer (`--inspect`), walks design branches by Frontier Rounds, separates *grillable* vs. *ungrillable* concerns, and records domain terminology in `GLOSSARY.md`.
- **6 Project Templates + 5 Device Overlays:** Defined in [`assets/repo-templates.json`](assets/repo-templates.json) covering `website`, `webapp`, `mobile_app`, `desktop_app`, `api_backend`, and `hybrid_ecosystem` plus `phone`, `tablet`, `desktop`, `tv` (10-Foot D-Pad UI), and `watch` (OLED glanceable UI).
- **Dynamic Ecosystem Handshake:** Detects installed sibling governors and automatically runs `i18n-governor` (`/locale/`) and `theme-style-governor` (`/<styles|themes>/` + device CSS overlays) during `--scaffold`.
- **Git & Architectural Doctor (`--doctor`):** Enforces `main` and `dev` branches, mandatory `/src/{img,video,audio,icons}/` and `/locale/` folders, root artifacts, and `.agent/project-blueprint.json`.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
project-architect-governor/
├── SKILL.md                      # Canonical Grill-Me & scaffolding workflow
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── architect_engine.py       # Inspector, Grill-Tree, Scaffolder & Doctor engine
│   └── check_update.py           # 24h cached update check gate
├── assets/
│   └── repo-templates.json       # 6 project templates, 5 device overlays & grill branches
└── references/
    └── REFERENCE.md              # Multi-device directory tree & form-factor matrix
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/project-architect-governor/scripts/check_update.py

# 1. Codebase-First workspace & governor inspection
python3 skills/project-architect-governor/scripts/architect_engine.py --inspect

# 2. Generate dynamic Grill-Me frontier questions for a project type & devices
python3 skills/project-architect-governor/scripts/architect_engine.py --grill-tree \
  --mode new --type webapp --devices "phone,tablet,desktop,tv,watch"

# 3. Scaffold template + device overlays + i18n/theme governor handshake
python3 skills/project-architect-governor/scripts/architect_engine.py --scaffold \
  --mode new --type webapp --devices "desktop,phone" --primary-lang es --target-langs "en,pt"

# 4. Audit repository structure against .agent/project-blueprint.json
python3 skills/project-architect-governor/scripts/architect_engine.py --doctor
```

---

## Installation

```bash
./scripts/install-skill.sh --skill project-architect-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
