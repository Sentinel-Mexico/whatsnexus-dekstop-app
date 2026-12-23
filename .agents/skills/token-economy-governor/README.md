# Token Economy Governor (`token-economy-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Bidirectional input and output token budget governor (`v1.4.0`) powered by incremental topological indexing, persistent AST symbol & line-span CodeLedger with surgical slicing (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`), SHA-256 quarantined script delegation (`--register-script` / `--delegate-script`), recoverable digests, unslop closures, and cryptographic handoff/resume (`--handoff` / `--resume`).

---

## Overview

`token-economy-governor` eliminates blind full-repository scanning, redundant file re-reads, quota-exhaustion session loss, and verbose conversational bloat. Using `economy_engine.py`, it patches `.agent/TOPOLOGY_MATRIX.md` in $O(\Delta)$, tracks session reads/edits in `.agent/session-codeledger.json` (`--record-touch` / `--session-ledger`), delegates repetitive refactors to `.agent/auto-scripts/` (`--delegate-script`), compiles secret-redacted `.agent/HANDOFF.md` & verifies `tree_sig` on resume (`--handoff` / `--resume`), archives noisy logs (`--exec-digest` / `--restore`), and enforces unslop turn summaries (`--turn-summary` / `--profile`).

---

## Key Capabilities

- **Incremental Topology Mind Map (`--ensure`, `--sync`):** Detects modified files via fast content/tree signatures and updates cross-file symbol dependency maps in $O(\Delta)$.
- **Targeted Subgraph Querying (`--query`):** Extracts only direct callers/callees at controlled `--depth` around a target file before editing.
- **Persistent AST CodeLedger & Surgical Symbol Slicing (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`):** Persists SHA-256 `node_sig`, active git diff hunks, and AST/polyglot symbol line maps (`L_start-L_end`) in `.agent/codeledger.json` so agents extract individual functions/classes instead of re-reading entire files.
- **Cross-Agent Handoff & Cryptographic Resume (`--handoff`, `--resume`):** Compiles `<300`-token L1/L2/L3 state into `.agent/HANDOFF.md` + `.agent/handoff-state.json` (redacting credentials/ABCT tokens) and verifies `tree_sig` on next-session bootstrap.
- **Quarantined Local-Script Delegation (`--list-scripts`, `--register-script`, `--delegate-script`):** Audits AST/lexical security rules (blocking network egress, self-poisoning banners, `shell=True`, `eval`, control-plane tampering), signs scripts with SHA-256 in `.agent/auto-scripts-registry.json`, strips ambient secrets, and returns `<120`-token clean payloads.
- **Unslop Turn Closure & Profiles (`--turn-summary`, `--profile`):** Emits compact `git diff --stat` JSON verdicts while preserving `db-migration-governor` SQL blocks and `sec-perf-governor` approval tables (`Clarity Override`).
- **Recoverable Command Digest Vault (`--exec-digest`, `--restore`) & Compaction (`--shrink-doc`):** Captures verbose logs in full on disk while compacting markdown contracts.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
token-economy-governor/
├── SKILL.md                      # Canonical skill contract & unslop bidirectional rules
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── economy_engine.py         # Incremental DSM topology, CodeLedger, delegation & vault engine
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Topology schema, vault protocol & output profiles
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates
python3 skills/token-economy-governor/scripts/check_update.py --soft

# 1. Ensure or incrementally synchronize repository topology map
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync

# 2. Sync CodeLedger, inspect untouched entry & slice a single symbol
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger src/app.py
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --read-symbol src/app.py:verify_token

# 3. Lookup, quarantine-register & delegate batch script + emit unslop turn summary
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --register-script .agent/auto-scripts/batch_rename.py --desc "Batch rename"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --delegate-script batch_rename.py --script-args "--dry-run"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary

# 4. Compile quota/context handoff & cryptographically resume session
python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
  --handoff --goal "Migrate auth middleware" --completed "Step 1" --in-progress "Step 2" --next "Verify"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
```

---

## Installation

```bash
./scripts/install-skill.sh --skill token-economy-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
