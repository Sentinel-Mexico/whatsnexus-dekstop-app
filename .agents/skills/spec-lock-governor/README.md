# Spec Lock Governor (`spec-lock-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic feature-freeze, AST/polyglot contract invariant locker, Architectural Decision Records (ADRs), and cross-session context handoff compiler (`v1.1.0`) preventing session amnesia and silent regressions during vibecoding workflows.

---

## Overview

`spec-lock-governor` freezes user-approved modules and architectural decisions inside `.agent/spec-locks.json`. Under `interface` locks, agents can refactor internals or add new capabilities while being blocked from breaking locked signatures, routes, CLI flags, or regex invariants. With `--record-adr` and `--compile-handoff`, teams also persist `ACCEPTED`/`SUPERSEDED` ADRs surfaced automatically in `--pre-flight` and generate an ultra-compact `.agent/CONTEXT_HANDOFF.md` (<250 tokens) across AI coding runtimes.

---

## Key Capabilities

- **Interface & Strict Contract Freezing (`--lock --mode interface|strict`):** Extracts public AST signatures (Python, TS/JS, Go, Rust, Shell), JSON keys, HTTP endpoints, and CLI `--flags` or SHA-256 hashes.
- **Architectural Decision Records (`--record-adr`, `--list-adrs`, `--supersede-adr`):** Persists `ADR-NNN` entries in `.agent/spec-locks.json` and surfaces matching `ACCEPTED` ADRs automatically during `--pre-flight`.
- **Cross-Session Context Handoff (`--compile-handoff`):** Compiles `.agent/CONTEXT_HANDOFF.md` (<250 tokens) from Git state, ADRs, locks, and sibling `.agent/*.json` gates.
- **Regex Semantic Invariants (`--must-contain`, `--must-not-contain`) & Control-Plane Shield (`--shield-control-plane`):** Guards critical patterns and `AGENTS.md`/`CLAUDE.md`/`catalog.schema.json`.
- **Pre-Flight Advisories & Post-Edit Gate (`--pre-flight`, `--verify`):** Cross-references `.agent/topology-index.json` 1-hop dependents and blocks regressions before release.
- **Human-Gated Evolution (`--refresh-lock`, `--unlock`) & 24h Update Check (`scripts/check_update.py`).**

---

## Directory Structure

```text
spec-lock-governor/
├── SKILL.md                      # Canonical skill contract & human-gated unlock rules
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── spec_lock_engine.py       # Contract locker, AST verifier & control-plane shield
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Signature compatibility arithmetic & error code catalog
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/spec-lock-governor/scripts/check_update.py --soft

# 1. Shield repository control-plane files & freeze feature contracts
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --shield-control-plane
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . \
  --lock --feature "core-engine" --mode interface --files src/service.py --must-contain "@require_auth"

# 2. Check active lock constraints before editing
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --pre-flight src/service.py

# 3. Verify working tree against all active locks & inspect ledger
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --verify
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --status

# 4. Evolve or release a lock only after explicit user authorization
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --refresh-lock "core-engine" --reason "Approved param update"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill spec-lock-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
