# Gouverneur SemVer Polyglotte (`semver-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gouverneur polyglotte de Gestion Sémantique de Version (**SemVer 2.0.0**) et de cycle de vie des releases (`v2.1.0`) avec analyse déterministe d'impact sur `git diff`, repli sur ledger/polyglotte sans imposer `package.json` et application du jalon post-`1.0.0`.

---

## Aperçu

`semver-governor` automatise la gestion des versions sémantiques dans `package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json` et `version.txt`. Il évalue l'impact des changements de manière heuristique (`--analyze-impact`), persiste les métadonnées du cycle actif dans `.agent/semver-ledger.json` pour éviter les doubles incrémentations lors d'une même tâche, prend en charge les pré-releases `alpha`/`beta`/`rc` et métadonnées de build, et s'intègre directement avec `version-sync` et `git-push-governor`.

---

## Capacités Clés

- **Analyseur Déterministe d'Impact de Diff (`--analyze-impact`) :** Recommande des incréments `major`, `minor` ou `patch` à partir des modifications indexées ou non indexées du dépôt.
- **Ledger de Cycle Anti-Inflation :** Enregistre `base_version` et `new_version` dans `.agent/semver-ledger.json` afin que les correctifs itératifs reclassent (`--reclassify`) ou annulent (`--rollback`) proprement la version au lieu de l'enfler.
- **Application du Jalon de Production Post-`1.0.0` :** Permet de promouvoir des artefacts pré-`1.0.0` ou en pré-release vers une version de production propre via `--finalize`.
- **Découverte de Manifestes Polyglottes (`--init-manifest`, `--bump`) :** Synchronise nativement les chaînes de version sur des manifestes multi-langages et le fichier texte `version.txt`.
- **Porte d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure des Répertoires

```text
semver-governor/
├── SKILL.md                      # Contrat canonique de la skill et règles SemVer
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour (cache 24h)
│   └── semver_bump.py            # Moteur polyglotte de bump SemVer, d'impact et de ledger
└── references/
    └── REFERENCE.md              # Spécification SemVer 2.0.0 et contrat du ledger
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/semver-governor/scripts/check_update.py

# 1. Inspecter les manifestes actuels et le ledger SemVer actif
python3 skills/semver-governor/scripts/semver_bump.py --status

# 2. Analyser de manière heuristique l'impact du git diff
python3 skills/semver-governor/scripts/semver_bump.py --analyze-impact

# 3. Exécuter un incrément SemVer (patch | minor | major | prerelease)
python3 skills/semver-governor/scripts/semver_bump.py --bump minor --reason "Ajout d'un nouveau module fonctionnel"

# 4. Reclasser ou annuler le cycle actif si nécessaire
python3 skills/semver-governor/scripts/semver_bump.py --reclassify --bump major --reason "Changement d'API incompatible"
python3 skills/semver-governor/scripts/semver_bump.py --rollback
```

---

## Installation

```bash
./scripts/install-skill.sh --skill semver-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
