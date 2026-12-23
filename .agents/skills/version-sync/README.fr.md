# Synchroniseur Universel de Versions (`version-sync`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-automatizacion-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Synchroniseur universel de versions polyglotte et auditeur de dérive (*drift*, `v2.1.0`) relié à `.agent/semver-ledger.json`, `pubspec.yaml`, `pyproject.toml`, `Cargo.toml`, `composer.json` et `version.txt`, tout en protégeant les journaux de modifications et les fichiers verrou (*lockfiles*).

---

## Présentation

`version-sync` garantit qu'une version de publication reste cohérente dans les fichiers de version en texte brut (`version.txt`, `VERSION`), les manifestes polyglottes (`package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`), les composants d'interface frontend, les constantes de code à l'exécution et les badges README. Les notes de version historiques et les fichiers verrou de paquets sont automatiquement protégés contre toute mutation involontaire.

---

## Capacités Clés

- **Résolution Double avec le Ledger :** Lit directement `base_version` et `new_version` depuis `.agent/semver-ledger.json` (ou accepte les drapeaux explicites `--from-version` / `--to-version`).
- **Découverte Agnostique des Cibles (`--discover`) :** Construit et maintient [`assets/version-manifest.json`](assets/version-manifest.json) à travers les manifestes, constantes de code et badges.
- **Bouclier de Fichiers Protégés :** Exclut automatiquement `CHANGELOG*.md`, `changelog*.md`, les fichiers verrou et les artefacts binaires ; isole `skills/` sauf si `--include-skills` est fourni.
- **Vérification de Dérive et Retour Arrière Atomique (`--verify`, `--rollback`) :** Confirme l'absence totale d'anciennes chaînes de version résiduelles ou restaure l'état antérieur propre de façon déterministe.
- **Porte d'Auto-Mise à Jour 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure des Dossiers

```text
version-sync/
├── SKILL.md                      # Contrat canonique de la skill et politique de protection
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── README.fr.md                  # Miroir de documentation en français
├── README.ru.md                  # Miroir de documentation en russe
├── README.zh.md                  # Miroir de documentation en chinois simplifié
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour en cache (24 h)
│   └── sync_version.py           # Moteur de découverte, propagation, vérification et retour arrière
├── assets/
│   └── version-manifest.json     # Emplacements de version suivis découverts
└── references/
    └── REFERENCE.md              # Référence technique et règles d'exclusion
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/version-sync/scripts/check_update.py

# 1. Découvrir les cibles de version suivies dans le dépôt
python3 skills/version-sync/scripts/sync_version.py --discover

# 2. Propager la nouvelle version SemVer depuis .agent/semver-ledger.json
python3 skills/version-sync/scripts/sync_version.py --sync

# 3. Auditer zéro dérive de version dans les fichiers suivis
python3 skills/version-sync/scripts/sync_version.py --verify

# 4. Restaurer les fichiers synchronisés vers base_version si nécessaire
python3 skills/version-sync/scripts/sync_version.py --rollback
```

---

## Installation

```bash
./scripts/install-skill.sh --skill version-sync --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
