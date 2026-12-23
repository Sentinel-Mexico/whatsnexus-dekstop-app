# API, MCP & CLI Architect (`api-mcp-cli-architect`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic polyglot hexagonal transport architect (`--lang python|ts|js|go|rust`), security-first scaffolder (`--scaffold-suite` / `--scaffold`), 21-rule protocol auditor, external `/llms.txt`/`.md` documentation router (`--reach-doc`), and missing MCP client discovery engine (`--check-mcp-reach`) (`v1.2.0`).

---

## Overview

`api-mcp-cli-architect` prevents fragmented endpoints, covert MCP poisoning, insecure CLI wrappers, and raw HTML prompt-injection leaks during vibecoding. It consumes verified domain services from `.agent/backend-ledger.json`, centralizes security invariants in `contracts.py` / `contracts.ts`, audits all 3 transport mediums (`0–100` Risk Score in `.agent/interface-ledger.json`), sanitizes external docs into `.agent/recovery-vault/`, and emits pre-hardened `.mcp.json` configurations for missing capabilities.

---

## Key Capabilities

- **Unified Hexagonal Transport Suite (`--scaffold-suite`):** Generates cohesive `contracts`, `api_router`, `mcp_server`, and `cli_main` modules (Python or TypeScript) wired to `.agent/backend-ledger.json`.
- **API, MCP & CLI 21-Rule Security Shield (`--audit`):** Audits auth guards, SSRF, RFC 9457 errors, MCP `stdio` purity, AutoMalTool/RTL poisoning, `AML.T0086`, `CVE-2025-6514`, CLI `shell=True`, `build_sanitized_env()`, `--dry-run`, `--timeout`, and `--json`.
- **External Docs Reach & Sanitizer (`--reach-doc`):** Routes via `.md` mirrors and `/llms.txt` (with SSRF checks and `SENTINEL_ABCT_TOKEN` support for `docs.bysentinel.dev`), strips scripts/Unicode/prompt-injections, and saves sanitized digests to `.agent/recovery-vault/`.
- **Missing MCP Client Discovery (`--check-mcp-reach --intent`):** Audits `.mcp.json` for capability gaps (`browser-automation`, `live-docs`, `web-research`, `database`, `repository`, `observability`) and emits pinned, secret-free `.mcp.json` configs.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and silent offline fallback.

---

## Directory Structure

```text
api-mcp-cli-architect/
├── SKILL.md                      # Canonical skill contract & transport invariants
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── interface_engine.py       # Hexagonal scaffolder & 21-rule security auditor
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Hexagonal architecture diagram & 21-rule matrix
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/api-mcp-cli-architect/scripts/check_update.py --soft

# 1. Run full or delta 21-rule audit across API, MCP (.mcp.json + servers), and CLI
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit --mode delta
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --status

# 2. Scaffold a unified 4-file Hexagonal Transport Suite (Python or TypeScript)
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold-suite python --name "core-gateway" --output-dir src/interfaces

# 3. Scaffold individual hardened adapters
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold mcp-ts --name "billing-mcp" --output src/interfaces/mcp_server.ts

# 4. Safe external documentation reach & missing MCP client discovery
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --reach-doc "https://docs.bysentinel.dev"
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --check-mcp-reach --intent "browser-automation"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill api-mcp-cli-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
