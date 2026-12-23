# Générateur Universel et Polyglotte de README (`readme-generator`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-documentacion-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Générateur polyglotte de `README.md` de niveau production résolvant dynamiquement la marque, l'auteur et la licence depuis `.agent/project-blueprint.json`, `LICENSE` et les manifestes du projet (`v2.1.0`).

---

## Aperçu

`readme-generator` extrait la télémétrie réelle du dépôt — manifestes, `.agent/semver-ledger.json`, catalogues `skills/`, dictionnaires `/locale/`, clés `.env.example` et ressources visuelles — tout en demandant en une seule interaction groupée la langue cible (`Anglais`, `Espagnol` ou `Miroir Bilingue`) et les modules optionnels, en préservant les blocs personnalisés `SENTINEL:CUSTOM`, en respectant la cadence de mise à jour tous les 5 changelogs et en vérifiant l'absence totale de liens relatifs cassés.

---

## Fonctionnalités Clés

- **Portail Groupé de Langue et de Modules (`--inspect`) :** Permet à l'utilisateur de choisir l'anglais principal + miroir espagnol (`Miroir Bilingue`), l'espagnol uniquement ou l'anglais uniquement, ainsi que 3 modules optionnels (Tableau Comparatif, Diagramme Mermaid d'Architecture et Sécurité, Structure du Dépôt).
- **Portail d'Isolation des Bumps de Version :** Renvoie de manière déterministe `reason: "version_bump_only"` lorsqu'un diff ne met à jour que des numéros de version, en déléguant strictement à `version-sync`.
- **Cadence de 5 Changements et Réinitialisation du Compteur (`--reset-counter`) :** Suit l'accumulation des changelogs via [`assets/readme-state.json`](assets/readme-state.json) afin que les README restent automatiquement à jour toutes les 5 versions.
- **Préservation des Blocs Personnalisés :** Protège les blocs rédigés manuellement délimités par `<!-- SENTINEL:CUSTOM:START -->` et `<!-- SENTINEL:CUSTOM:END -->`.
- **Auditeur Post-Écriture des Liens et Placeholders (`--verify`) :** Valide les liens vers les fichiers locaux et bloque les jetons placeholder non résolus ou les modèles vides.
- **Portail d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure du Répertoire

```text
readme-generator/
├── SKILL.md                      # Contrat canonique de la skill et protocole de saisie groupée
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── scripts/
│   ├── check_update.py           # Portail de vérification de mise à jour avec cache 24 h
│   └── readme_engine.py          # Extracteur de métadonnées polyglotte, portail de cadence et auditeur de liens
├── assets/
│   └── readme-state.json         # État de suivi de la cadence des changelogs
└── references/
    └── REFERENCE.md              # Blueprint des sections, catalogue des badges et règles de vérification
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/readme-generator/scripts/check_update.py

# 1. Inspecter la télémétrie du projet, la cadence du changelog et le motif d'activation
python3 skills/readme-generator/scripts/readme_engine.py --inspect

# 2. Auditer le README.md généré ou son miroir pour détecter les liens cassés et placeholders
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.md
python3 skills/readme-generator/scripts/readme_engine.py --verify --file README.es.md

# 3. Réinitialiser le compteur de cadence de 5 changements après la mise à jour de la documentation
python3 skills/readme-generator/scripts/readme_engine.py --reset-counter
```

---

## Installation

```bash
./scripts/install-skill.sh --skill readme-generator --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
