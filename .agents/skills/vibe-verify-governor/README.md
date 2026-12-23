# Vibe Verify Governor (`vibe-verify-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-calidad-0EA5E9?style=for-the-badge)](../README.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Deterministic `shell=False` runtime verification gate, anti-hallucination firewall, strict 3-phase `ub-mode` gate (`--ub-gate`: `CRAP < 10`, minimal edit, assertion strength, `--mutate-check`), polyglot TDD (`--audit-tdd`, `--scaffold-test` for Python, TS/JS, Go, Rust), root smoke build, flexible E2E (Playwright, Cypress, `--e2e-cmd`), and circuit breaker (`v1.4.0`).

---

## Overview

`vibe-verify-governor` closes the gap between implementation Domain Skills and `semver-governor`. Before any release or completion claim is accepted, it takes non-destructive Git shadow snapshots (`--snapshot`), scans edited files for AI-truncated placeholders, merge conflicts, debuggers, and secrets (`--audit-slop`), evaluates Cyclomatic Complexity ($CC \le 10$), CRAP < 10, nesting depth, unreachable code, and DRY clones (`--audit-clean`), compiles modified files plus 1-hop dependents (`--verify`), runs timeout-guarded tests (`--test-cmd`), and trips an `OPEN` circuit breaker on repeated loops.

---

## Key Capabilities

- **Pre-Flight Shadow Snapshots (`--snapshot`):** Records immutable `git stash create` checkpoints in `.agent/verify-ledger.json` without mutating branch history.
- **Anti-Slop & Security Firewall (`--audit-slop`):** Blocks lazy LLM ellipsis truncation, unimplemented agent stubs, Git conflict markers, leftover `debugger`/`breakpoint()` calls, broken local imports, and high-entropy credentials ($H \ge 3.65$).
- **Clean Code, Complexity & CRAP < 10 Gate (`--audit-clean`):** Computes Python/polyglot McCabe Cyclomatic Complexity, CRAP score against test mentions, nesting depth (`> 4`), length (`> 65`), parameter arity (`> 6`), unreachable code, and 8-line DRY clones.
- **Blast-Radius Polyglot Verification (`--verify`):** Cross-references `.agent/topology-index.json` (`in<-` dependents) and validates Python (`ast` + `py_compile`), JSON (`json.loads`), POSIX Bash (`bash -n`), Node JS (`node --check`), TypeScript (`tsc --noEmit`), and Rust (`cargo check`).
- **Strict `ub-mode` Gate & Shadow Mutation Testing (`--ub-gate`, `--audit-minimal-edit`, `--audit-assertions`, `--mutate-check`):** Enforces minimal diff churn (`<=65%`), `CRAP < 10`, zero DRY clones, non-hollow/non-tautological assertions, and lightweight single-operator mutation testing with unconditional byte-exact restoration.
- **Closed-Loop TDD & Test Scaffolding (`--audit-tdd`, `--scaffold-test`):** Audits production modules for paired unit tests (`test_*.py`, `*.test.ts`) and scaffolds deterministic `unittest`/`vitest` stubs for public symbols.
- **Root Smoke Build & Playwright E2E (`--smoke-build`, `--scaffold-e2e`, `--e2e`):** Executes `npx tsc --noEmit` + `npm run build` (or native root builds) from `/` and runs headless Playwright E2E trapping `console.error`, `pageerror`, and HTTP `>= 500`, feeding failures into `.agent/verify-ledger.json`.
- **Sandboxed Test Runner (`--test-cmd`, `--timeout`):** Filters destructive shell commands, strips sensitive env vars, enforces strict timeouts, and archives raw logs in `.agent/recovery-vault/`.
- **Anti-Death-Spiral Circuit Breaker (`--rollback`, `--reset-circuit`):** Automatically opens after 2 identical consecutive error fingerprints or 3 consecutive failures, forcing snapshot rollback or root-cause analysis.
- **24-Hour Self-Update Gate:** Includes [`scripts/check_update.py`](scripts/check_update.py) with local caching and offline fallback.

---

## Directory Structure

```text
vibe-verify-governor/
├── SKILL.md                      # Canonical skill contract & verification protocol
├── README.md                     # Primary English documentation
├── README.es.md                  # Spanish mirror documentation
├── scripts/
│   ├── check_update.py           # 24h cached update check gate
│   └── verify_engine.py          # Deterministic firewall, compiler, sandbox & circuit breaker
├── assets/                       # Local update cache & runtime assets directory
└── references/
    └── REFERENCE.md              # Formal contract, circuit breaker & security specification
```

---

## Usage & CLI Commands

```bash
# 0. Check for skill updates (Stage 0)
python3 skills/vibe-verify-governor/scripts/check_update.py --soft

# 1. Capture a non-destructive pre-edit snapshot
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"

# 2. Run static anti-slop firewall & Clean Code CRAP < 10 / DRY complexity audit
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-slop
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-clean

# 3. Run ub-mode gate, shadow mutation check, TDD, root smoke build & verify
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-tdd
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --smoke-build
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --audit-clean --test-cmd "bash ./scripts/validate-skills.sh"

# 4. Roll back to last clean snapshot or inspect/reset circuit breaker
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --status
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "Root cause resolved"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill vibe-verify-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Skills Catalog](../README.md) · [Cluster Root](../../README.md) · [Contract (`SKILL.md`)](SKILL.md)
