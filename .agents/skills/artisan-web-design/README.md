# Artisan Web Design (`artisan-web-design`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Unified anti-AI-slop web design, optional archetypes (`--archetype custom`, `--brand-override`), copywriting firewall, modern web platform engineering, hardened `.pptx` converter (Zip-Bomb/Zip-Slip guards), and 16:9 HTML slide decks (`v1.2.0`).

---

## Overview

`artisan-web-design` prevents generic, template-looking AI frontends by enforcing business-kind archetype routing (`--deal`), structured `DESIGN.md` / `PRODUCT.md` contracts, modern native Web Platform APIs (`OKLCH`, `light-dark()`, `@container`, CSS subgrid, View Transitions, Popover, native `<dialog>`), a 19-signal copy/visual firewall, and deterministic source auditing via `design_engine.py --lint`.

---

## Key Capabilities

- **18 Curated Aesthetic Archetypes:** Defined in [`assets/archetypes.json`](assets/archetypes.json) alongside perceptual token baselines in [`assets/tokens-base.css`](assets/tokens-base.css).
- **Business-Kind Routing (`--deal`):** Resolves palette, typography, layout rhythm, and hero structure based on target business kind and mode.
- **Contract-Driven Builds (`--init-contracts`):** Generates structured `DESIGN.md` and `PRODUCT.md` specifications before writing UI code.
- **Deterministic Anti-Slop & Legacy Scanner (`--lint`):** Detects generic clichés, banned visual patterns, and legacy CSS/JS constructs in target codebases.
- **Native 16:9 HTML Presentations & Stdlib PPTX Converter (`--scaffold-slides`, `--convert-pptx`, `--lint-slides`):** Generates fixed `1920x1080` (`16:9`) zero-dependency decks with View Transitions, `G`/`F`/`S`/keyboard navigation, `@media print` PDF export, Python stdlib `.pptx` parsing, and 60–80 word cognitive-density linting.
- **On-Demand Deep Reference Guides (`--guide`):** Loads specific chapters from `references/` only when needed, minimizing context token consumption.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) for remote version checks with local caching and offline fallback.

---

## Directory Structure

```text
artisan-web-design/
├── SKILL.md                              # Canonical skill contract & workflow
├── README.md                             # Primary English documentation
├── README.es.md                          # Spanish mirror documentation
├── scripts/
│   ├── check_update.py                   # 24h cached update check gate
│   └── design_engine.py                  # Deterministic archetype, contract & lint engine
├── assets/
│   ├── archetypes.json                   # 18 curated web design archetypes
│   └── tokens-base.css                   # Perceptual OKLCH & light-dark() baseline tokens
└── references/
    ├── business-routing-plans.md         # Business-kind routing & layout plans
    ├── design-md-spec.md                 # 9-section DESIGN.md specification
    ├── gates-and-sloplint.md             # 19 Anti-AI signals & sloplint rules
    ├── modern-web-platform.md            # Baseline & modern web APIs manual
    └── steer-playbooks.md                # Tactical steering playbooks (/bolder, /distill, etc.)
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/artisan-web-design/scripts/check_update.py

# 1. Deal an archetype plan for a business kind
python3 skills/artisan-web-design/scripts/design_engine.py --deal --kind saas-devtools

# 2. Initialize DESIGN.md and PRODUCT.md contracts
python3 skills/artisan-web-design/scripts/design_engine.py --init-contracts --target .

# 3. Audit source code for AI slop & legacy patterns
python3 skills/artisan-web-design/scripts/design_engine.py --lint --target ./src

# 4. Scaffold, convert (.pptx) & audit native 16:9 (1920x1080) HTML presentations
python3 skills/artisan-web-design/scripts/design_engine.py --root . --scaffold-slides --title "Architecture Deck" --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --convert-pptx deck.pptx --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --lint-slides slides.html

# 5. Load a specific reference guide on demand
python3 skills/artisan-web-design/scripts/design_engine.py --guide --mode modern-web-platform
```

---

## Installation

```bash
./scripts/install-skill.sh --skill artisan-web-design --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
