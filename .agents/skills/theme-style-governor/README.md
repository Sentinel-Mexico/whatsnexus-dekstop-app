# Universal Theme, Style & Responsive Governor (`theme-style-governor`)

[![Version](https://img.shields.io/badge/version-2.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Universal visual architecture, W3C design tokens, selectable `--theme-policy` (`dual-os | dark-only | light-only | multi-theme`), **100% Responsive Shield**, and **library/aesthetic-agnostic 60fps UX Motion & Zero-CLS Shield** (`v2.2.0`).

---

## Overview

`theme-style-governor` centralizes all styling inside a user-selected master vault (`styles` or `themes`) structured into 7 specialized subfolders (`tokens/`, `themes/`, `base/`, `layouts/`, `components/`, `utilities/`, `adapters/`) plus a single `@layer` entry point `index.css`. It restricts themes exclusively to `light.json` and `dark.json`, automatically follows the visitor's OS/Browser preference (`system` default until manual override), enforces zero hardcoded styles, and blocks responsive viewport/layout traps.

---

## Key Capabilities

- **Strict Master Folder & 7-Subfolder Architecture (`--configure`):** Provisions `/styles/` or `/themes/` alongside [`assets/themes-presets.json`](assets/themes-presets.json) (`light` and `dark` only).
- **OS-First Auto Detection (`--compile`):** Emits `@media (prefers-color-scheme: dark)` rules in `base/variables.css`, zero-FOUC `adapters/fouc-guard.js`, and reactive `adapters/theme-switcher.ts`.
- **100% Native Responsive Shield (`layouts/responsive.css`):** Ships `320px–4K` mobile-first breakpoints, `env(safe-area-inset-*)` notch padding, `44x44px` (`2.75rem`) `@media (pointer: coarse)` touch targets, `.table-responsive`, and i18n overflow guards.
- **Hardcoded, Responsive & 60fps Motion Scanners (`--scan-hardcoded`, `--scan-responsive`, `--scan-motion`):** Blocks raw hex/rgb literals, inline styles, stock Tailwind color utilities, missing viewport tags, fixed pixel widths (`>320px`), `100vh`/`100vw` traps, unwrapped `<table>`, rigid grids, `transition: all`, CPU layout animations, sluggish durations (`>=400ms`), linear spatial easing, and unreserved `<img>` CLS jumps.
- **Aesthetic-Agnostic 60fps Shield (`utilities/animations.css`):** Ships GPU layer isolation (`.gpu-layer`), `@starting-style` mount transitions (`.motion-enter`), tactile press scaling (`--scale-press`), `.skeleton-box` shimmer (`contain: layout paint`), and `prefers-reduced-motion` without locking into any UI library or fixed design language.
- **Full Audit Gate (`--audit`):** Verifies 100% `light` <-> `dark` token parity, WCAG AA contrast (`>= 4.5:1`), zero hardcoded visuals, zero responsive violations, and zero 60fps motion traps.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
theme-style-governor/
├── SKILL.md                      # Canonical skill contract & 6 invariants
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── theme_manager.py          # Configurator, compiler, hardcoded & responsive auditor
├── assets/
│   └── themes-presets.json       # Official light (Alabaster Crisp) & dark (Carbon Slate) presets
└── references/
    └── REFERENCE.md              # 7-subfolder map, OS auto-detection & scanner rulebook
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/theme-style-governor/scripts/check_update.py

# 1. Inspect official light & dark presets
python3 skills/theme-style-governor/scripts/theme_manager.py --list-themes

# 2. Configure master folder ('styles' or 'themes'), modes & primary theme
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name styles --modes both --primary dark

# 3. Normalize stray CSS files & scan for hardcoded / responsive / 60fps motion violations
python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion

# 4. Run the full verification audit gate (exit 0 only when synced)
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

---

## Installation

```bash
./scripts/install-skill.sh --skill theme-style-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
