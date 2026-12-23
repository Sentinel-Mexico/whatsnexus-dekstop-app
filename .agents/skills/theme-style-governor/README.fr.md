# Gouverneur Universel de Thèmes, Styles et Réactivité (`theme-style-governor`)

[![Version](https://img.shields.io/badge/version-2.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Architecture visuelle universelle, Design Tokens W3C, `--theme-policy` sélectionnable (`dual-os | dark-only | light-only | multi-theme`), **bouclier 100 % réactif** et **bouclier de fluidité UX 60fps Zero-CLS agnostique aux bibliothèques et à l'esthétique** (`v2.2.0`).

---

## Présentation

`theme-style-governor` centralise tous les styles dans un dossier maître unique choisi par l'utilisateur (`styles` ou `themes`), structuré en 7 sous-dossiers spécialisés (`tokens/`, `themes/`, `base/`, `layouts/`, `components/`, `utilities/`, `adapters/`) et un point d'entrée `@layer` unique `index.css`. Il restreint les thèmes exclusivement à `light.json` et `dark.json`, suit automatiquement les préférences du système d'exploitation ou du navigateur (`system` par défaut jusqu'à remplacement manuel), interdit les styles codés en dur et bloque les pièges de mise en page réactive.

---

## Capacités Clés

- **Dossier Maître Strict et Architecture en 7 Sous-Dossiers (`--configure`) :** Provisionne `/styles/` ou `/themes/` avec [`assets/themes-presets.json`](assets/themes-presets.json) (`light` et `dark` uniquement).
- **Détection Automatique du Système d'Exploitation (`--compile`) :** Génère des règles `@media (prefers-color-scheme: dark)` dans `base/variables.css`, une protection zéro-FOUC `adapters/fouc-guard.js` et un contrôleur réactif `adapters/theme-switcher.ts`.
- **Bouclier Réactif Natif 100 % (`layouts/responsive.css`) :** Fournit des points de rupture mobile-first `320px–4K`, un espacement d'encoche `env(safe-area-inset-*)`, des cibles tactiles de `44x44px` (`2.75rem`) via `@media (pointer: coarse)`, `.table-responsive` et des garde-fous de débordement i18n.
- **Scanners Déterministes de Code en Dur, Réactivité et Mouvement 60fps (`--scan-hardcoded`, `--scan-responsive`, `--scan-motion`) :** Bloque les littéraux `#hex`/`rgb()` bruts, les styles en ligne, les utilitaires de couleur Tailwind par défaut, l'absence de balise `<meta name="viewport">`, les largeurs fixes en pixels (`>320px`), les pièges `100vh`/`100vw`, les `<table>` sans conteneur, les grilles rigides, `transition: all`, les animations CPU de mise en page, les durées lentes (`>=400ms`), le lissage `linear` et les sauts CLS sur les `<img>` sans dimensions réservées.
- **Bouclier 60fps Agnostique à l'Esthétique (`utilities/animations.css`) :** Fournit l'isolation de couche GPU (`.gpu-layer`), les transitions de montage `@starting-style` (`.motion-enter`), l'échelle tactile à la pression (`--scale-press`), l'effet shimmer `.skeleton-box` (`contain: layout paint`) et `prefers-reduced-motion` sans imposer aucune bibliothèque UI ni langage visuel figé.
- **Porte d'Audit Complète (`--audit`) :** Vérifie une parité 100 % `light` <-> `dark`, un contraste WCAG AA (`>= 4.5:1`), zéro valeur visuelle codée en dur, zéro violation de réactivité et zéro piège de fluidité 60fps.
- **Porte d'Auto-Mise à Jour 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne.

---

## Structure des Dossiers

```text
theme-style-governor/
├── SKILL.md                      # Contrat canonique de la skill et 6 invariants
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Miroir de documentation en espagnol
├── README.fr.md                  # Miroir de documentation en français
├── README.ru.md                  # Miroir de documentation en russe
├── README.zh.md                  # Miroir de documentation en chinois simplifié
├── scripts/
│   ├── check_update.py           # Porte de vérification des mises à jour en cache (24 h)
│   └── theme_manager.py          # Configurateur, compilateur et auditeur de code en dur et réactivité
├── assets/
│   └── themes-presets.json       # Préréglages officiels light (Alabaster Crisp) et dark (Carbon Slate)
└── references/
    └── REFERENCE.md              # Carte des 7 sous-dossiers, détection OS et règles des scanners
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/theme-style-governor/scripts/check_update.py

# 1. Inspecter les préréglages officiels light et dark
python3 skills/theme-style-governor/scripts/theme_manager.py --list-themes

# 2. Configurer le dossier maître ('styles' ou 'themes'), les modes et le thème principal
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name styles --modes both --primary dark

# 3. Normaliser les fichiers CSS dispersés et rechercher les violations en dur / réactivité / 60fps
python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion

# 4. Exécuter la porte d'audit de vérification complète (exit 0 uniquement si synchronisé)
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

---

## Installation

```bash
./scripts/install-skill.sh --skill theme-style-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
