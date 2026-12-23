# Gouverneur d'Économie de Tokens (`token-economy-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gouverneur bidirectionnel de budget de tokens en entrée et en sortie (`v1.4.0`), propulsé par l'indexation topologique incrémentale, un CodeLedger AST persistant avec découpage chirurgical (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`), une délégation de scripts en quarantaine SHA-256 (`--register-script` / `--delegate-script`), des condensés récupérables, des clôtures *unslop* et un transfert/reprise cryptographique (`--handoff` / `--resume`).

---

## Présentation

`token-economy-governor` élimine l'analyse aveugle de dépôts complets, les relectures redondantes de fichiers, la perte de session par épuisement de quota et la verbosité conversationnelle inutile. Grâce à `economy_engine.py`, il met à jour `.agent/TOPOLOGY_MATRIX.md` en $O(\Delta)$, suit les lectures et modifications de session dans `.agent/session-codeledger.json` (`--record-touch` / `--session-ledger`), délègue les refactorisations répétitives vers `.agent/auto-scripts/` (`--delegate-script`), compile `.agent/HANDOFF.md` sans secrets et vérifie `tree_sig` à la reprise (`--handoff` / `--resume`), archive les journaux verbeux (`--exec-digest` / `--restore`) et impose des résumés de tour *unslop* (`--turn-summary` / `--profile`).

---

## Capacités Clés

- **Carte Mentale Topologique Incrémentale (`--ensure`, `--sync`) :** Détecte les fichiers modifiés via des signatures rapides de contenu et d'arborescence, et met à jour les cartes de dépendances de symboles entre fichiers en $O(\Delta)$.
- **Requêtes Ciblées de Sous-Graphe (`--query`) :** Extrait uniquement les appelants/appelés directs à une profondeur `--depth` contrôlée autour d'un fichier cible avant modification.
- **CodeLedger AST Persistant et Découpage Chirurgical de Symboles (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`) :** Persiste `node_sig` SHA-256, les hunks actifs de `git diff` et les cartes de lignes des symboles AST/polyglottes (`L_start-L_end`) dans `.agent/codeledger.json` afin que les agents extraient des fonctions ou classes isolées au lieu de relire des fichiers entiers.
- **Transfert Inter-Agents et Reprise Cryptographique (`--handoff`, `--resume`) :** Compile l'état L1/L2/L3 (`<300` tokens) dans `.agent/HANDOFF.md` + `.agent/handoff-state.json` (en masquant les identifiants et jetons ABCT) et vérifie `tree_sig` lors de l'amorçage de la session suivante.
- **Délégation Locale de Scripts en Quarantaine (`--list-scripts`, `--register-script`, `--delegate-script`) :** Audite les règles de sécurité AST/lexicales (bloquant les sorties réseau, les bannières d'auto-empoisonnement, `shell=True`, `eval`, et la falsification du plan de contrôle), signe les scripts en SHA-256 dans `.agent/auto-scripts-registry.json`, purge les secrets d'environnement et renvoie des charges utiles propres de `<120` tokens.
- **Clôture de Tour *Unslop* et Profils (`--turn-summary`, `--profile`) :** Émet des verdicts JSON compacts de `git diff --stat` tout en préservant les blocs SQL de `db-migration-governor` et les tableaux d'approbation de `sec-perf-governor` (`Clarity Override`).
- **Coffre de Condensés de Commandes Récupérables (`--exec-digest`, `--restore`) et Compaction (`--shrink-doc`) :** Capture intégralement les journaux verbeux sur disque tout en compactant les contrats markdown.
- **Porte d'Auto-Mise à Jour 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure des Dossiers

```text
token-economy-governor/
├── SKILL.md                      # Contrat canonique de la skill et règles bidirectionnelles unslop
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── README.fr.md                  # Miroir de documentation en français
├── README.ru.md                  # Miroir de documentation en russe
├── README.zh.md                  # Miroir de documentation en chinois simplifié
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour en cache (24 h)
│   └── economy_engine.py         # Moteur de topologie DSM incrémentale, CodeLedger, délégation et coffre
├── assets/                       # Répertoire de cache local et de ressources d'exécution
└── references/
    └── REFERENCE.md              # Schéma topologique, protocole de coffre et profils de sortie
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill
python3 skills/token-economy-governor/scripts/check_update.py --soft

# 1. Initialiser ou synchroniser incrémentalement la carte topologique du dépôt
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync

# 2. Synchroniser le CodeLedger, inspecter une entrée non modifiée et découper un symbole unique
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger src/app.py
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --read-symbol src/app.py:verify_token

# 3. Lister, enregistrer en quarantaine, déléguer un script en lot et émettre un résumé unslop
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --register-script .agent/auto-scripts/batch_rename.py --desc "Renommage en lot"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --delegate-script batch_rename.py --script-args "--dry-run"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary

# 4. Compiler le transfert de quota/contexte et reprendre la session de manière cryptographique
python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
  --handoff --goal "Migrer le middleware auth" --completed "Étape 1" --in-progress "Étape 2" --next "Vérifier"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
```

---

## Installation

```bash
./scripts/install-skill.sh --skill token-economy-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
