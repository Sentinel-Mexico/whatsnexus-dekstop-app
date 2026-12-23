# Gouverneur Git Push et Double Changelog (`git-push-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Orchestrateur interactif de Git push et synchroniseur insensible à la casse de doubles changelogs (`v2.1.0`), intégré nativement avec `semver-governor` (`.agent/semver-ledger.json`) et `version-sync`.

---

## Aperçu

`git-push-governor` s'exécute strictement à l'issue d'un cycle de tâches terminé pour inspecter les branches Git locales et distantes (`--discover`), confirmer la destination cible (`dev`, `main`, `both`, une branche spécifique ou `none`) avec l'utilisateur, mettre à jour de manière idempotente `changelog.md` et/ou `changelog-dev.md` selon Keep a Changelog, exécuter les hooks de synchronisation pre-push, créer le commit de release atomique, pousser vers le dépôt distant et clôturer le cycle SemVer actif.

---

## Fonctionnalités Clés

- **Découverte des Branches et du Ledger (`--discover`) :** Signale les différences dans l'arbre de travail, les branches locales disponibles, la branche active, les noms des dépôts distants et les métadonnées de cycle de `.agent/semver-ledger.json`.
- **Synchronisation Idempotente de Double Changelog (`--sync-changelog`) :** Met à jour `changelog.md` (`main`) et/ou `changelog-dev.md` (`dev`) sans dupliquer les titres `## [version]`.
- **Hooks Pre-Push du Gouverneur (`--execute`) :** Appelle automatiquement `version-sync` et les hooks d'indexation du dépôt avant l'indexation Git (`staging`) et le commit.
- **Push Multi-Branches Sécurisé :** Gère les pushs sur une seule branche (`dev` ou `main`), les pushs doubles synchronisés (`both`) ou l'annulation locale uniquement (`none`).
- **Portail d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure du Répertoire

```text
git-push-governor/
├── SKILL.md                      # Contrat canonique de la skill et portail d'activation
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── scripts/
│   ├── check_update.py           # Portail de vérification de mise à jour avec cache 24 h
│   └── push_governor.py          # Moteur déterministe de branches, changelog et push
└── references/
    └── REFERENCE.md              # Référence technique et règles de format du changelog
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/git-push-governor/scripts/check_update.py

# 1. Découvrir les branches, les deltas de l'arbre de travail et l'état du ledger SemVer
python3 skills/git-push-governor/scripts/push_governor.py --discover

# 2. Mettre à jour les fichiers changelog localement sans commit ni push
python3 skills/git-push-governor/scripts/push_governor.py --sync-changelog main

# 3. Exécuter la synchronisation atomique du changelog, les hooks, le commit et le push
python3 skills/git-push-governor/scripts/push_governor.py --execute main
python3 skills/git-push-governor/scripts/push_governor.py --execute both
python3 skills/git-push-governor/scripts/push_governor.py --execute none
```

---

## Installation

```bash
./scripts/install-skill.sh --skill git-push-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
