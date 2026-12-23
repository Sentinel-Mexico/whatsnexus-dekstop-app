# Gouverneur de Sécurité et de Performance (`sec-perf-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-seguridad-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Auditeur de sécurité déterministe, vérificateur adversarial de vulnérabilités et gouverneur de performance d'exécution (`v1.0.0`) avec suivi additif de couverture dans `.agent/sec-perf-ledger.json` et validation humaine obligatoire avant tout correctif.

---

## Aperçu

`sec-perf-governor` associe la chasse aux vulnérabilités guidée par une couverture additive sur 10 classes OWASP, CWE, AI/LLM et d'épuisement des ressources à une vérification adversariale stricte. Les fichiers inchangés réutilisent leur enregistrement de couverture SHA-256 à 16 caractères (`node_sig`), les faux positifs réfutés sont supprimés via `rejected_fingerprints`, les pistes non résolues conservent le statut `needs_validation` sans sévérité gonflée, et aucune modification du code source n'a lieu sans autorisation humaine explicite tout en préservant le savoir-faire visuel et UX.

---

## Capacités Clés

- **Analyse Additive Delta et Complète (`--scan --mode delta|full`) :** Cartographie les frontières de confiance (`HTTP_ENDPOINT`, `CLI_OR_ARGV_INPUT`, `WEBHOOK_OR_RPC`, `AI_LLM_BOUNDARY`, `FILE_OR_STORAGE_INGEST`) et analyse les fichiers modifiés ainsi que les dépendants à 1 saut depuis `.agent/topology-index.json`.
- **10 Classes de Chasse Sécurité et Performance :** Détecte les injections SQL (`CWE-89`), injections de commandes/code (`CWE-78/94`), XSS (`CWE-79`), désérialisation non sécurisée (`CWE-502`), puits d'exécution AI/LLM (`CWE-94`), secrets à haute entropie (`CWE-798`), contournements CORS/TLS (`CWE-942`), Prototype Pollution (`CWE-1321`), blocages d'I/O synchrone, boucles N+1 (via AST Python), minuteurs trop fréquents, ReDoS (`CWE-1333`) et requêtes sans limite.
- **Verdicts Adversariaux à Trois États (`--record-verdict`) :** Impose `confirmed` (avec trace `source -> sink` et sévérité), `needs_validation` (avec `unresolved_fact` et sévérité `null`), ou `rejected` (archivé par empreinte).
- **Contrôle d'Intégrité du Schéma et Rapports Neutres (`--validate-ledger`, `--export-report`) :** Valide les invariants de `.agent/sec-perf-ledger.json` et exporte `.agent/SEC_PERF_REPORT.md`.
- **Préservation UX et Porte d'Approbation Humaine :** Bloque tout correctif automatique pendant les audits et protège les jetons de design et animations régis par `artisan-web-design` et `theme-style-governor`.
- **Porte d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure des Répertoires

```text
sec-perf-governor/
├── SKILL.md                      # Contrat canonique de la skill et porte d'approbation humaine
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour (cache 24h)
│   └── sec_perf_engine.py        # Scanner additif, chasseur AST/regex et validateur de ledger
├── assets/                       # Cache local des mises à jour et ressources d'exécution
└── references/
    └── REFERENCE.md              # Taxonomie des 10 classes de chasse et règles de préservation UX
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/sec-perf-governor/scripts/check_update.py --soft

# 1. Exécuter une analyse additive (mode delta pour le vibecoding ou audit complet du dépôt)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full

# 2. Enregistrer un verdict adversarial pour un résultat candidat
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH --trace "input -> sink"

# 3. Valider l'intégrité du ledger, consulter l'état de la porte et exporter le rapport Markdown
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

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
