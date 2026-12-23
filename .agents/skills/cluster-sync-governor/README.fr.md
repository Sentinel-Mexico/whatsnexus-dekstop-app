# Gouverneur de Synchronisation du Cluster (`cluster-sync-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Catégorie](https://img.shields.io/badge/Cat%C3%A9gorie-gobernanza-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Réconciliation du catalogue du cluster, auditeur de parité documentaire bilingue EN/ES et auditeur sémantique de collisions de déclencheurs (`v1.1.0`), maintenant `skills/*/SKILL.md`, `scripts/check_update.py`, `catalog.json` et tous les README synchronisés sur l'ensemble des skills du cluster.

---

## Capacités Clés

- **Réconciliation des Versions du Catalogue (`--reconcile-catalog --auto-fix`) :** Audite et corrige les dérives de version par skill entre `SKILL.md`, `check_update.py` et `catalog.json`.
- **Parité Documentaire Bilingue (`--verify-bilingual-docs`) :** Valide les lignes de tableaux des README EN/ES, les badges du cluster et des skills, les sélecteurs de langue et les liens localisés.
- **Audit Sémantique des Collisions de Déclencheurs (`--audit-triggers`) :** Mesure le recouvrement de Jaccard par paires sur tous les champs `description` des skills et signale les déclencheurs conflictuels avant publication.
- **Zéro Dépendance Externe :** Fonctionne exclusivement sur la bibliothèque standard Python 3.10+.

---

## Utilisation

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
