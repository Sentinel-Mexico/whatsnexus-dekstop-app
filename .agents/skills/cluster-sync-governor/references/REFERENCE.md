# Cluster Sync Governor — Reference Specification

## 1. Version Reconciliation Matrix
`cluster_sync_engine.py --reconcile-catalog` treats each skill's `SKILL.md` frontmatter `metadata.version` as the canonical version for that skill and verifies alignment against:
1. `skills/<skill>/scripts/check_update.py` (`LOCAL_VERSION` / `CURRENT_VERSION` / `SKILL_VERSION`, or dynamic `SKILL.md` parsing).
2. `catalog.json` `"skills"` entry `"version"`.

When `--auto-fix` is passed, mismatched `check_update.py` constants and `catalog.json` skill entries are synchronized atomically without altering `catalog.json`'s cluster-level `"version"`.

## 2. Bilingual Documentation Parity (`--verify-bilingual-docs`)
`cluster_sync_engine.py --verify-bilingual-docs` audits:
- Root `README.md` and `README.es.md` badge alignment with `catalog.json` `cluster.version`.
- Skill index table completeness, version parity against `SKILL.md`, and EN/ES target links (`README.md` vs `README.es.md`) in root and `skills/` index docs, plus rejecting English `skills/README.md` references inside `README.es.md`.
- Every `skills/<skill>/README.md` and `skills/<skill>/README.es.md` version badge and `[English](README.md) | [Español](README.es.md)` switcher.

---

## 3. Semantic Trigger Collision Auditing
`cluster_sync_engine.py --audit-triggers` tokenizes every `SKILL.md` frontmatter `description`, removes language stop words and shared boilerplate terms, validates the `1–1024` character limit, and computes pairwise Jaccard similarity:

$$\mathrm{Jaccard}(A, B) = \frac{|T_A \cap T_B|}{|T_A \cup T_B|}$$

Pairs with similarity $\ge 0.45$ (configurable via `--threshold`) fail the audit so maintainers keep skill trigger scopes distinct.
