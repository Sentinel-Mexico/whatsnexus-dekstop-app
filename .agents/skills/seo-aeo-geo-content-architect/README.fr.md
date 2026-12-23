# Architecte de Contenu SEO, AEO & GEO (`seo-aeo-geo-content-architect`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-contenido-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Architecte d'optimisation pour les moteurs de recherche (**SEO**), les moteurs de réponse (**AEO**) et les moteurs génératifs (**GEO**) avec politique `--visibility-policy` sélectionnable (`public-growth | selective-ai | private-noindex`), profil éditorial `--tone-profile` personnalisable, validation JSON-LD `@graph` et gouvernance des robots d'indexation (`v1.1.0`).

---

## Aperçu

`seo-aeo-geo-content-architect` régit la rédaction web, les pages d'atterrissage produit/service, les articles piliers, les études de cas, les métadonnées et les données structurées afin que le contenu soit classé efficacement dans la recherche Google classique, les AI Overviews, les extraits enrichis et les moteurs génératifs (ChatGPT, Perplexity, Gemini, Claude).

---

## Capacités Clés

- **Linter de Découpage RAG et GEO-Bench (`--lint`) :** Audite la hiérarchie des titres, la densité d'entités, la lisibilité rapide, les paragraphes d'introduction à réponse directe et les règles syntaxiques E-E-A-T 2.0.
- **Validateur JSON-LD `@graph` (`--validate-schema`) :** Valide les entités Schema.org interconnectées par rapport à [`assets/jsonld-graph-template.json`](assets/jsonld-graph-template.json) et [`references/schema-graph-spec.md`](references/schema-graph-spec.md).
- **Gouvernance des Bots IA et `llms.txt` (`--governance`) :** Audite les politiques `robots.txt` entre robots de récupération (retrieval) et robots d'entraînement, et vérifie la conformité de `llms.txt`.
- **Matrices d'Adaptation par Moteur :** Guides de référence spécialisés dans [`references/engine-adaptation-matrix.md`](references/engine-adaptation-matrix.md) et [`assets/output-blueprint.md`](assets/output-blueprint.md).
- **Porte d'Auto-Mise à Jour sur 24 Heures :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure des Répertoires

```text
seo-aeo-geo-content-architect/
├── SKILL.md                              # Contrat canonique de la skill et critères d'activation
├── README.md                             # Documentation principale en anglais
├── README.es.md                          # Miroir de documentation en espagnol
├── scripts/
│   ├── check_update.py                   # Porte de vérification des mises à jour (cache 24h)
│   └── seo_geo_aeo_engine.py             # Moteur de lint éditorial, JSON-LD et gouvernance des crawlers
├── assets/
│   ├── jsonld-graph-template.json        # Modèle Schema.org @graph interconnecté
│   └── output-blueprint.md               # Plan de livrable éditorial structuré
└── references/
    ├── engine-adaptation-matrix.md       # Règles d'optimisation par moteur (Google, ChatGPT, Perplexity, etc.)
    ├── geo-eeat-syntactic-rules.md       # Règles de découpage RAG et rédaction E-E-A-T 2.0
    └── schema-graph-spec.md              # Spécification des entités JSON-LD @graph
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/seo-aeo-geo-content-architect/scripts/check_update.py

# 1. Auditer un contenu Markdown/HTML selon les standards SEO, AEO et GEO
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --lint --file path/to/page.md

# 2. Valider les données structurées JSON-LD @graph
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --validate-schema --file path/to/schema.json

# 3. Inspecter la gouvernance robots.txt et llms.txt à la racine d'un projet
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --governance --domain https://example.com
```

---

## Installation

```bash
./scripts/install-skill.sh --skill seo-aeo-geo-content-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
