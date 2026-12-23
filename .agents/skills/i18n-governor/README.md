# Universal i18n & Localization Governor (`i18n-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-localizacion-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Universal internationalization (`i18n`) and localization governor (`v2.1.0`) supporting any `--source-locale`, `.agent/project-blueprint.json` `custom_brand_terms` whitelisting, and a 51-language + BCP-47 catalog under `/locale/`.

---

## Overview

`i18n-governor` eliminates hardcoded UI strings, unifies fragmented translation folders (`locales/`, `i18n/`, `messages/`) into `/locale/` (per isolated workspace in monorepos), extracts optimized missing-key diffs, blocks raw untranslated copies from the base language, validates dynamic `{var}` placeholders, and enforces 100% key parity across every configured language before task completion.

---

## Key Capabilities

- **Primary Reference + 51-Language Catalog:** Powered by [`assets/languages-51.json`](assets/languages-51.json) and persisted in `.agent/i18n-config.json`.
- **Canonical `/locale/` Normalization (`--normalize-dirs`):** Migrates legacy translation folders cleanly into `/locale/` per domain without mixing frontend, backend, or API scopes.
- **Zero-Hardcoding Source Scanner (`--scan-hardcoded`):** Scans JSX/TSX/Vue/HTML/Python source files to flag hardcoded UI text before translation.
- **Token-Efficient Diffs & Patching (`--get-diff`, `--apply-patch`):** Extracts only missing keys and atomically patches target `.json` dictionaries.
- **100% Parity & Placeholder Gate (`--audit`):** Rejects missing keys, identical un-localized fallback strings, and broken `{var}` interpolations.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
i18n-governor/
├── SKILL.md                      # Canonical skill contract & 5 governance pillars
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── i18n_manager.py           # Deterministic i18n configurator, scanner & auditor
├── assets/
│   └── languages-51.json         # Official 51-language ISO catalog
└── references/
    └── REFERENCE.md              # Technical reference & monorepo domain isolation rules
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/i18n-governor/scripts/check_update.py

# 1. Configure primary language & target languages
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary es --targets "en,pt,fr,de"

# 2. Normalize legacy i18n directories into /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 3. Scan source code for hardcoded UI strings
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded

# 4. Extract missing keys & patch a target language
python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env frontend --target en
python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '{"nav.home":"Home"}' --env frontend --target en

# 5. Mandatory 100% parity audit gate
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

---

## Installation

```bash
./scripts/install-skill.sh --skill i18n-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
