---
name: cluster-sync-governor
description: "Cluster catalog reconciliation, bilingual documentation parity auditor (--verify-bilingual-docs), and trigger-collision checker (v1.1.0). Audits and fixes version parity across skills/*/SKILL.md, check_update.py, catalog.json, and EN/ES READMEs (--reconcile-catalog --auto-fix), and checks pairwise Jaccard similarity across all skill descriptions (--audit-triggers)."
license: MIT
compatibility: Universal (Python 3.10+, Git CLI — Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf)
metadata:
  author: "Sentinel Mexico"
  version: "1.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/cluster-sync-governor"
  category: gobernanza
allowed-tools: Bash(python3:*) Read Write
---

# Cluster Sync Governor (Catalog Reconciliation & Trigger Collision Shield)

Maintain canonical catalog health across all repository skills by deterministically reconciling per-skill versions (`SKILL.md` -> `check_update.py` -> `catalog.json`) and auditing inter-skill activation descriptions for semantic collisions.

---

## Stage 0: Version Freshness Gate (24-Hour Cache)

```bash
python3 skills/cluster-sync-governor/scripts/check_update.py --soft
```

---

## Stage 1: Catalog & Per-Skill Version Reconciliation (`--reconcile-catalog`)

Audit whether every `skills/<skill>/SKILL.md` version matches `skills/<skill>/scripts/check_update.py` (`LOCAL_VERSION` / `CURRENT_VERSION`) and its entry in `catalog.json`:

```bash
# Audit-only check (exits 1 if any drift is detected)
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog

# Auto-fix hardcoded check_update.py constants and catalog.json skill versions
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
```

### Reconciliation Rules:
1. `skills/<name>/SKILL.md` (`metadata.version`) is the authoritative version source for each individual skill.
2. `catalog.json` `"cluster.version"` governs the overall cluster release and is never auto-bumped by skill reconciliation.
3. Hardcoded `LOCAL_VERSION`, `CURRENT_VERSION`, or `SKILL_VERSION` constants inside `check_update.py` are updated in place when `--auto-fix` is provided; scripts that read `SKILL.md` dynamically are marked `dynamic_skill_md`.

---

## Stage 2: Bilingual Documentation Parity Audit (`--verify-bilingual-docs`)

Verify EN/ES parity, table version rows, per-skill badges, language switchers, and localized cross-links across root (`README.md` / `README.es.md`), index (`skills/README.md` / `skills/README.es.md`), and every `skills/*/README(.es)?.md`:

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
```

---

## Stage 3: Semantic Trigger Collision Audit (`--audit-triggers`)

Ensure no two skills in `skills/*/SKILL.md` share overly overlapping activation phrasing in frontmatter `description`:

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

- Strips language stop words and generic cluster terms, then computes pairwise Jaccard similarity across all skill `description` fields.
- Flags pairs exceeding `--threshold` (default `0.45`), missing descriptions, or descriptions exceeding `1024` characters.
- Exit code `0` confirms `"status": "PASSED"` with zero semantic collisions; exit code `1` reports colliding pairs.

---

## Stage 4: Cluster Inventory Status (`--status`)

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --status
```

Consult [`references/REFERENCE.md`](references/REFERENCE.md) for threshold tuning and CI validation integration.
