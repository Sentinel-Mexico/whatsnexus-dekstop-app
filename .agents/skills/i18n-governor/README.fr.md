# Gouverneur Universel d'Internationalisation et de Localisation (`i18n-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-localizacion-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gouverneur universel d'internationalisation (`i18n`) et de localisation (`v2.1.0`) prenant en charge tout `--source-locale`, la liste blanche `custom_brand_terms` depuis `.agent/project-blueprint.json` et un catalogue de 51 langues + balises BCP-47 sous `/locale/`.

---

## Aperçu

`i18n-governor` élimine les chaînes d'interface codées en dur, unifie les dossiers de traduction fragmentés (`locales/`, `i18n/`, `messages/`) dans `/locale/` (par espace de travail isolé dans les monorepos), extrait des diffs optimisés de clés manquantes, bloque les copies brutes non traduites issues de la langue de base, valide les variables dynamiques `{var}` et impose une parité de clés à 100 % sur toutes les langues configurées avant la fin de la tâche.

---

## Fonctionnalités Clés

- **Référence Principale + Catalogue de 51 Langues :** Propulsé par [`assets/languages-51.json`](assets/languages-51.json) et persisté dans `.agent/i18n-config.json`.
- **Normalisation Canonique dans `/locale/` (`--normalize-dirs`) :** Migre proprement les anciens dossiers de traduction vers `/locale/` par domaine sans mélanger les périmètres frontend, backend ou API.
- **Analyseur Zero-Hardcoding du Code Source (`--scan-hardcoded`) :** Analyse les fichiers sources JSX/TSX/Vue/HTML/Python afin de signaler le texte d'interface codé en dur avant la traduction.
- **Diffs et Correctifs Économes en Tokens (`--get-diff`, `--apply-patch`) :** Extrait uniquement les clés manquantes et applique de façon atomique des correctifs aux dictionnaires `.json` cibles.
- **Portail de Parité 100 % et d'Espaces Réservés (`--audit`) :** Rejette les clés manquantes, les chaînes de repli identiques non localisées et les interpolations `{var}` cassées.
- **Portail d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure du Répertoire

```text
i18n-governor/
├── SKILL.md                      # Contrat canonique de la skill et 5 piliers de gouvernance
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── scripts/
│   ├── check_update.py           # Portail de vérification de mise à jour avec cache 24 h
│   └── i18n_manager.py           # Configurateur, analyseur et auditeur i18n déterministe
├── assets/
│   └── languages-51.json         # Catalogue officiel ISO de 51 langues
└── references/
    └── REFERENCE.md              # Référence technique et règles d'isolation des domaines en monorepo
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/i18n-governor/scripts/check_update.py

# 1. Configurer la langue principale et les langues cibles
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary es --targets "en,pt,fr,de"

# 2. Normaliser les anciens répertoires i18n vers /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 3. Analyser le code source à la recherche de chaînes UI codées en dur
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded

# 4. Extraire les clés manquantes et appliquer un correctif à une langue cible
python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env frontend --target en
python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '{"nav.home":"Home"}' --env frontend --target en

# 5. Portail d'audit obligatoire de parité à 100 %
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

---

## Installation

```bash
./scripts/install-skill.sh --skill i18n-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
