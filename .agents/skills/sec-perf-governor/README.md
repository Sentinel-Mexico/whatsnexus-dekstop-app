# Security & Performance Governor (`sec-perf-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-seguridad-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic security auditor, adversarial vulnerability verifier, and runtime performance governor (`v1.0.0`) with additive coverage tracking in `.agent/sec-perf-ledger.json` and human-in-the-loop patch gating.

---

## Overview

`sec-perf-governor` unites additive coverage-led security hunting across 10 OWASP, CWE, AI/LLM, and resource-exhaustion classes with strict adversarial verification. Unchanged files reuse their 16-char SHA-256 `node_sig` coverage record, disproved false positives are suppressed via `rejected_fingerprints`, unresolved leads carry `needs_validation` without inflated severity, and no source edits happen until explicit human authorization while preserving visual/UX craftsmanship.

---

## Key Capabilities

- **Additive Delta & Full Scanning (`--scan --mode delta|full`):** Maps trust boundaries (`HTTP_ENDPOINT`, `CLI_OR_ARGV_INPUT`, `WEBHOOK_OR_RPC`, `AI_LLM_BOUNDARY`, `FILE_OR_STORAGE_INGEST`) and scans modified files + 1-hop dependents from `.agent/topology-index.json`.
- **10 Security & Performance Hunting Classes:** Detects SQLi (`CWE-89`), Command/Code Injection (`CWE-78/94`), XSS (`CWE-79`), Unsafe Deserialization (`CWE-502`), AI/LLM execution sinks (`CWE-94`), High-Entropy Secrets (`CWE-798`), CORS/TLS bypasses (`CWE-942`), Prototype Pollution (`CWE-1321`), sync I/O stalls, N+1 loops (via Python AST), tight timers, ReDoS (`CWE-1333`), and unbounded queries.
- **Tri-State Adversarial Verdicts (`--record-verdict`):** Enforces `confirmed` (with `source -> sink` trace and severity), `needs_validation` (with `unresolved_fact` and `null` severity), or `rejected` (archived by fingerprint).
- **Schema Integrity Gate & Neutral Reports (`--validate-ledger`, `--export-report`):** Validates `.agent/sec-perf-ledger.json` invariants and exports `.agent/SEC_PERF_REPORT.md`.
- **UX Preservation & Human Approval Gate:** Blocks automatic patching during audits and protects design tokens/animations governed by `artisan-web-design` and `theme-style-governor`.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
sec-perf-governor/
├── SKILL.md                      # Canonical skill contract & human approval gate
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── sec_perf_engine.py        # Additive scanner, AST/regex hunter & ledger validator
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # 10 Hunting Classes taxonomy & UX preservation rules
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/sec-perf-governor/scripts/check_update.py --soft

# 1. Run additive scan (delta mode for vibecoding or full repo audit)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full

# 2. Record adversarial verdict for a candidate finding
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH --trace "input -> sink"

# 3. Validate ledger integrity, check gate status & export Markdown report
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --status
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --export-report
```

---

## Installation

```bash
./scripts/install-skill.sh --skill sec-perf-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
