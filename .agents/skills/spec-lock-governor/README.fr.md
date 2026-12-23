# Gouverneur de Verrouillage de Spécifications (`spec-lock-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gouverneur déterministe de gel fonctionnel, verrouilleur d'invariants de contrats AST/polyglottes, registres de décisions architecturales (ADR) et compilateur de transfert de contexte inter-sessions (`v1.1.0`) prévenant l'amnésie de session et les régressions silencieuses lors des flux de vibecoding.

---

## Aperçu

`spec-lock-governor` fige les modules approuvés par l'utilisateur et les décisions architecturales dans `.agent/spec-locks.json`. Sous verrou `interface`, les agents peuvent refactoriser l'implémentation interne ou ajouter de nouvelles capacités tout en étant empêchés de casser les signatures, routes, `--flags` CLI ou invariants regex verrouillés. Grâce à `--record-adr` et `--compile-handoff`, les équipes conservent également des ADR `ACCEPTED`/`SUPERSEDED` affichés automatiquement lors de `--pre-flight` et génèrent un fichier ultra-compact `.agent/CONTEXT_HANDOFF.md` (<250 jetons) exploitable entre différents environnements de codage IA.

---

## Capacités Clés

- **Gel de Contrats Interface et Strict (`--lock --mode interface|strict`) :** Extrait les signatures AST publiques (Python, TS/JS, Go, Rust, Shell), clés JSON, points de terminaison HTTP et `--flags` CLI ou empreintes SHA-256.
- **Registres de Décisions Architecturales (`--record-adr`, `--list-adrs`, `--supersede-adr`) :** Persiste les entrées `ADR-NNN` dans `.agent/spec-locks.json` et expose automatiquement les ADR `ACCEPTED` correspondants pendant `--pre-flight`.
- **Transfert de Contexte Inter-Sessions (`--compile-handoff`) :** Compile `.agent/CONTEXT_HANDOFF.md` (<250 jetons) à partir de l'état Git, des ADR, des verrous et des portes `.agent/*.json` associées.
- **Invariants Sémantiques Regex (`--must-contain`, `--must-not-contain`) et Bouclier du Plan de Contrôle (`--shield-control-plane`) :** Protège les motifs critiques ainsi que `AGENTS.md`/`CLAUDE.md`/`catalog.schema.json`.
- **Avertissements Pre-Flight et Porte Post-Édition (`--pre-flight`, `--verify`) :** Croise les dépendants à 1 saut de `.agent/topology-index.json` et bloque les régressions avant publication.
- **Évolution Sous Contrôle Humain (`--refresh-lock`, `--unlock`) et Vérification 24h (`scripts/check_update.py`).**

---

## Structure des Répertoires

```text
spec-lock-governor/
├── SKILL.md                      # Contrat canonique de la skill et règles de déverrouillage humain
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour (cache 24h)
│   └── spec_lock_engine.py       # Verrouilleur de contrats, vérificateur AST et bouclier du plan de contrôle
├── assets/                       # Cache local des mises à jour et ressources d'exécution
└── references/
    └── REFERENCE.md              # Arithmétique de compatibilité des signatures et catalogue des codes d'erreur
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/spec-lock-governor/scripts/check_update.py --soft

# 1. Protéger les fichiers du plan de contrôle du dépôt et geler les contrats fonctionnels
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --shield-control-plane
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . \
  --lock --feature "core-engine" --mode interface --files src/service.py --must-contain "@require_auth"

# 2. Vérifier les contraintes de verrouillage actives avant toute modification
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --pre-flight src/service.py

# 3. Vérifier la copie de travail par rapport aux verrous actifs et inspecter le ledger
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --verify
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --status

# 4. Faire évoluer ou libérer un verrou uniquement après autorisation explicite de l'utilisateur
python3 skills/spec-lock-governor/scripts/spec_lock_engine.py --root . --refresh-lock "core-engine" --reason "Mise à jour de paramètre approuvée"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill spec-lock-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
