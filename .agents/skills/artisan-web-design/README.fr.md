# Artisan Web Design (`artisan-web-design`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Catégorie](https://img.shields.io/badge/Cat%C3%A9gorie-diseno-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Super-skill unifiée de design web anti-AI-slop, archétypes optionnels (`--archetype custom`, `--brand-override`), pare-feu éditorial, ingénierie de plateforme web moderne, convertisseur `.pptx` durci (protections Zip-Bomb/Zip-Slip) et présentations HTML 16:9 (`v1.2.0`).

---

## Aperçu

`artisan-web-design` évite les interfaces IA génériques et standardisées en imposant un routage d'archétypes par type d'activité (`--deal`), des contrats structurés `DESIGN.md` / `PRODUCT.md`, des API natives modernes de la plateforme web (`OKLCH`, `light-dark()`, `@container`, CSS subgrid, View Transitions, Popover, `<dialog>` natif), un pare-feu visuel et rédactionnel à 19 signaux, ainsi qu'un audit déterministe du code source via `design_engine.py --lint`.

---

## Capacités Clés

- **18 Archétypes Esthétiques Sélectionnés :** Définis dans [`assets/archetypes.json`](assets/archetypes.json) avec des bases de tokens perceptuels dans [`assets/tokens-base.css`](assets/tokens-base.css).
- **Routage par Type d'Activité (`--deal`) :** Détermine la palette, la typographie, le rythme de mise en page et la structure du hero selon le secteur d'activité et le mode cible.
- **Développement Guidé par Contrats (`--init-contracts`) :** Génère des spécifications structurées `DESIGN.md` et `PRODUCT.md` avant d'écrire le moindre code UI.
- **Scanner Déterministe Anti-Slop et Legacy (`--lint`) :** Détecte les clichés génériques, les motifs visuels bannis et les constructions CSS/JS héritées dans les bases de code cibles.
- **Présentations HTML 16:9 Natives et Convertisseur PPTX Stdlib (`--scaffold-slides`, `--convert-pptx`, `--lint-slides`) :** Génère des présentations `1920x1080` (`16:9`) sans dépendance externe avec View Transitions, navigation `G`/`F`/`S`/clavier, export PDF `@media print`, analyse `.pptx` en bibliothèque standard Python et contrôle de densité cognitive (60–80 mots).
- **Guides de Référence Approfondis à la Demande (`--guide`) :** Charge uniquement les chapitres requis depuis `references/`, minimisant la consommation de tokens de contexte.
- **Passerelle d'Auto-Mise à Jour (24 h) :** Inclut [`scripts/check_update.py`](scripts/check_update.py) pour la vérification de version distante avec cache local et repli hors ligne.

---

## Structure du Répertoire

```text
artisan-web-design/
├── SKILL.md                              # Contrat canonique de la skill et workflow
├── README.md                             # Documentation principale en anglais
├── README.es.md                          # Documentation miroir en espagnol
├── README.fr.md                          # Documentation miroir en français
├── README.ru.md                          # Documentation miroir en russe
├── README.zh.md                          # Documentation miroir en chinois simplifié
├── scripts/
│   ├── check_update.py                   # Passerelle de vérification de mise à jour (cache 24 h)
│   └── design_engine.py                  # Moteur déterministe d'archétypes, de contrats et de lint
├── assets/
│   ├── archetypes.json                   # 18 archétypes de design web sélectionnés
│   └── tokens-base.css                   # Tokens de base perceptuels OKLCH et light-dark()
└── references/
    ├── business-routing-plans.md         # Plans de routage et mise en page par secteur
    ├── design-md-spec.md                 # Spécification en 9 sections pour DESIGN.md
    ├── gates-and-sloplint.md             # 19 signaux anti-IA et règles sloplint
    ├── modern-web-platform.md            # Manuel Baseline et API web modernes
    └── steer-playbooks.md                # Playbooks tactiques (/bolder, /distill, etc.)
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/artisan-web-design/scripts/check_update.py

# 1. Attribuer un plan d'archétype pour un type d'activité
python3 skills/artisan-web-design/scripts/design_engine.py --deal --kind saas-devtools

# 2. Initialiser les contrats DESIGN.md et PRODUCT.md
python3 skills/artisan-web-design/scripts/design_engine.py --init-contracts --target .

# 3. Auditer le code source contre les motifs AI-slop et legacy
python3 skills/artisan-web-design/scripts/design_engine.py --lint --target ./src

# 4. Générer, convertir (.pptx) et auditer des présentations HTML 16:9 (1920x1080)
python3 skills/artisan-web-design/scripts/design_engine.py --root . --scaffold-slides --title "Architecture Deck" --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --convert-pptx deck.pptx --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --lint-slides slides.html

# 5. Charger un guide de référence spécifique à la demande
python3 skills/artisan-web-design/scripts/design_engine.py --guide --mode modern-web-platform
```

---

## Installation

```bash
./scripts/install-skill.sh --skill artisan-web-design --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
