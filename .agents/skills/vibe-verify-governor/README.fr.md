# Gouverneur de Vérification Runtime (`vibe-verify-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-calidad-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Porte de vérification runtime déterministe (`shell=False`), pare-feu anti-hallucination, porte stricte `ub-mode` en 3 phases (`--ub-gate` : `CRAP < 10`, édition minimale, force des assertions, `--mutate-check`), TDD polyglotte (`--audit-tdd`, `--scaffold-test` pour Python, TS/JS, Go, Rust), smoke build racine, E2E flexible (Playwright, Cypress, `--e2e-cmd`) et disjoncteur (*circuit breaker*, `v1.4.0`).

---

## Présentation

`vibe-verify-governor` comble le fossé entre les *Domain Skills* d'implémentation et `semver-governor`. Avant toute acceptation de livraison ou d'achèvement, il capture des instantanés Git fantômes non destructifs (`--snapshot`), analyse les fichiers modifiés à la recherche de marqueurs tronqués par IA, de conflits de fusion, de débogueurs et de secrets (`--audit-slop`), évalue la complexité cyclomatique ($CC \le 10$), CRAP < 10, la profondeur d'imbrication, le code mort et les clones DRY (`--audit-clean`), compile les fichiers modifiés ainsi que leurs dépendants à 1 saut (`--verify`), exécute des tests protégés par délai d'attente (`--test-cmd`) et déclenche un disjoncteur `OPEN` en cas de boucles répétitives.

---

## Capacités Clés

- **Instantanés Fantômes Pré-Vol (`--snapshot`) :** Enregistre des points de contrôle immuables `git stash create` dans `.agent/verify-ledger.json` sans altérer l'historique des branches.
- **Pare-Feu Anti-Slop et Sécurité (`--audit-slop`) :** Bloque la troncature paresseuse par points de suspension LLM, les stubs d'agents non implémentés, les marqueurs de conflit Git, les appels résiduels `debugger`/`breakpoint()`, les imports locaux cassés et les identifiants à haute entropie ($H \ge 3.65$).
- **Porte Clean Code, Complexité et CRAP < 10 (`--audit-clean`) :** Calcule la complexité cyclomatique de McCabe Python/polyglotte, le score CRAP par croisement avec les tests, la profondeur d'imbrication (`> 4`), la longueur (`> 65`), l'arité des paramètres (`> 6`), le code inaccessible et les clones DRY de 8 lignes.
- **Vérification Polyglotte du Rayon d'Impact (`--verify`) :** Croise les dépendants `in<-` dans `.agent/topology-index.json` et valide Python (`ast` + `py_compile`), JSON (`json.loads`), POSIX Bash (`bash -n`), Node JS (`node --check`), TypeScript (`tsc --noEmit`) et Rust (`cargo check`).
- **Porte Stricte `ub-mode` et Tests de Mutation Fantômes (`--ub-gate`, `--audit-minimal-edit`, `--audit-assertions`, `--mutate-check`) :** Impose une variation minimale du diff (`<=65%`), `CRAP < 10`, zéro clone DRY, des assertions non creuses/non tautologiques et des tests de mutation légers à opérateur unique avec restauration exacte à l'octet près.
- **TDD en Boucle Fermée et Génération de Tests (`--audit-tdd`, `--scaffold-test`) :** Audite les modules de production pour vérifier la présence de tests unitaires appariés (`test_*.py`, `*.test.ts`) et génère des squelettes déterministes `unittest`/`vitest` pour les symboles publics.
- **Smoke Build Racine et E2E Playwright (`--smoke-build`, `--scaffold-e2e`, `--e2e`) :** Exécute `npx tsc --noEmit` + `npm run build` (ou les builds natifs racine) depuis `/` ainsi que des tests Playwright E2E sans tête interceptant `console.error`, `pageerror` et HTTP `>= 500`, en alimentant `.agent/verify-ledger.json`.
- **Exécuteur de Tests en Bac à Sable avec Timeout (`--test-cmd`, `--timeout`) :** Filtre les commandes shell destructrices, purge les variables d'environnement sensibles, applique des délais stricts et archive les journaux bruts dans `.agent/recovery-vault/`.
- **Disjoncteur Anti-Spirale de la Mort (`--rollback`, `--reset-circuit`) :** Passe automatiquement à l'état `OPEN` après 2 empreintes d'erreur consécutives identiques ou 3 échecs consécutifs, imposant la restauration d'un instantané ou l'analyse de la cause racine.
- **Porte d'Auto-Mise à Jour 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure des Dossiers

```text
vibe-verify-governor/
├── SKILL.md                      # Contrat canonique de la skill et protocole de vérification
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── README.fr.md                  # Miroir de documentation en français
├── README.ru.md                  # Miroir de documentation en russe
├── README.zh.md                  # Miroir de documentation en chinois simplifié
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour en cache (24 h)
│   └── verify_engine.py          # Pare-feu déterministe, compilateur, bac à sable et disjoncteur
├── assets/                       # Répertoire de cache local et de ressources d'exécution
└── references/
    └── REFERENCE.md              # Contrat formel, disjoncteur et spécification de sécurité
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/vibe-verify-governor/scripts/check_update.py --soft

# 1. Capturer un instantané non destructif avant modification
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"

# 2. Exécuter le pare-feu statique anti-slop et l'audit de complexité Clean Code CRAP < 10 / DRY
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-slop
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-clean

# 3. Exécuter la porte ub-mode, la vérification par mutation, le TDD, le smoke build racine et --verify
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-tdd
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --smoke-build
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --audit-clean --test-cmd "bash ./scripts/validate-skills.sh"

# 4. Restaurer le dernier instantané propre ou inspecter/réinitialiser le disjoncteur
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --status
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "Cause racine résolue"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill vibe-verify-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
