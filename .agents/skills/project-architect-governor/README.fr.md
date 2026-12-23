# Architecte Universel de Projets et Gouverneur Grill-Me (`project-architect-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Architecte universel de projets multi-appareils, générateur polyglotte (`scaffolder`) et intervieweur systématique `grill-me` par arbre de conception (`v2.1.0`) régi par `.agent/project-blueprint.json` avec une totale neutralité vis-à-vis des choix de l'utilisateur.

---

## Aperçu

`project-architect-governor` met à l'épreuve les décisions d'architecture avant d'écrire la moindre ligne de code grâce à une **inspection Codebase-First** (`--inspect`) et des **cycles par frontières** (`--grill-tree`) assortis de Réponses Recommandées justifiées, puis génère de façon déterministe des structures de dépôt personnalisables couvrant 6 types de projets, 5 facteurs de forme d'appareils et 3 modes de cycle de vie (`new`, `adaptation`, `integration`).

---

## Fonctionnalités Clés

- **Protocole `grill-me` par Frontières :** Ne pose jamais de questions auxquelles le dépôt peut déjà répondre (`--inspect`), parcourt les branches de conception par cycles de frontière, sépare les décisions *grillable* des décisions *ungrillable* et consigne la terminologie du domaine dans `GLOSSARY.md`.
- **6 Modèles de Projet + 5 Surcouches d'Appareils :** Définis dans [`assets/repo-templates.json`](assets/repo-templates.json), couvrant `website`, `webapp`, `mobile_app`, `desktop_app`, `api_backend` et `hybrid_ecosystem`, ainsi que `phone`, `tablet`, `desktop`, `tv` (interface 10-Foot D-Pad) et `watch` (interface OLED consultable d'un coup d'œil).
- **Handshake Dynamique avec l'Écosystème :** Détecte les gouverneurs frères installés et exécute automatiquement `i18n-governor` (`/locale/`) et `theme-style-governor` (`/<styles|themes>/` + surcouches CSS par appareil) lors de `--scaffold`.
- **Docteur Git et Architectural (`--doctor`) :** Impose les branches `main` et `dev`, les dossiers obligatoires `/src/{img,video,audio,icons}/` et `/locale/`, les artefacts racine ainsi que `.agent/project-blueprint.json`.
- **Portail d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure du Répertoire

```text
project-architect-governor/
├── SKILL.md                      # Contrat canonique Grill-Me et workflow de scaffolding
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── scripts/
│   ├── architect_engine.py       # Moteur d'inspection, Grill-Tree, Scaffolder et Doctor
│   └── check_update.py           # Portail de vérification de mise à jour avec cache 24 h
├── assets/
│   └── repo-templates.json       # 6 modèles de projet, 5 surcouches d'appareils et branches grill
└── references/
    └── REFERENCE.md              # Arborescence multi-appareils et matrice des facteurs de forme
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/project-architect-governor/scripts/check_update.py

# 1. Inspection Codebase-First de l'espace de travail et des gouverneurs détectés
python3 skills/project-architect-governor/scripts/architect_engine.py --inspect

# 2. Générer des questions dynamiques de frontière Grill-Me selon le type de projet et les appareils
python3 skills/project-architect-governor/scripts/architect_engine.py --grill-tree \
  --mode new --type webapp --devices "phone,tablet,desktop,tv,watch"

# 3. Générer le modèle + les surcouches d'appareils + le handshake avec i18n/theme-style
python3 skills/project-architect-governor/scripts/architect_engine.py --scaffold \
  --mode new --type webapp --devices "desktop,phone" --primary-lang es --target-langs "en,pt"

# 4. Auditer la structure du dépôt par rapport à .agent/project-blueprint.json
python3 skills/project-architect-governor/scripts/architect_engine.py --doctor
```

---

## Installation

```bash
./scripts/install-skill.sh --skill project-architect-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
