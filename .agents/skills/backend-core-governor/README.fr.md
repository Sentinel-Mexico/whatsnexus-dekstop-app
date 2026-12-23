# Gouverneur du Noyau Backend (`backend-core-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Catégorie](https://img.shields.io/badge/Cat%C3%A9gorie-arquitectura-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Noyau backend polyglotte déterministe (16+ langages), style d'architecture sélectionnable via `--arch-style` (`hexagonal`, `clean`, `mvc`, `serverless`, `minimal-script`, etc.), parité des contrats d'environnement et gouverneur des services de domaine (`v1.1.0`) exportant `.agent/backend-ledger.json`.

---

## Aperçu

`backend-core-governor` durcit le noyau interne des systèmes backend lors du vibecoding à haute vélocité. Avant que les couches de protocole externes REST/GraphQL, MCP ou CLI n'enveloppent la logique métier, il vérifie une parité à 100 % des variables d'environnement avec `.env.example`, bloque les secrets serveur sous des préfixes frontend publics, élimine les bouchons mock temporaires dans les services de production, vérifie les migrations SQL/ORM et la résilience aux erreurs, et exporte un catalogue vérifié `handshake_catalog`.

---

## Capacités Clés

- **Parité du Contrat d'Environnement et Frontière Client (`--audit-env`, `--sync-env-example`) :** Extrait les lectures de variables d'environnement en Python, JS/TS, Go, Rust, PHP et Shell, signale les déclarations manquantes, bloque les secrets serveur préfixés par `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_`/`REACT_APP_` et génère des valeurs de remplacement sûres dans `.env.example`.
- **Hygiène Anti-Mock (`--audit-mocks`) :** Signale les collections codées en dur `mock*`/`fake*`, les commentaires résiduels de bouchons de base de données et les temporisations simulées dans les services de production hors des répertoires de test.
- **Sécurité de la Couche Données et des Migrations (`--audit-data`) :** Inventorie les entités Prisma, SQLAlchemy/Django/SQLModel, Drizzle et DDL SQL tout en détectant les instructions `DROP TABLE`/`DROP COLUMN`/`TRUNCATE` non protégées et les blocs silencieux `except: pass` / `catch {}`.
- **Résilience des Services (`--audit`) :** Utilise l'analyse AST Python pour repérer les appels HTTP sortants (`requests`, `httpx`, `urlopen`) dépourvus de bornes `timeout=` explicites.
- **Registre de Handshake Aval (`.agent/backend-ledger.json`) :** Publie les `env_contracts`, `data_models` et `domain_services` vérifiés pour les constructeurs d'API, MCP et CLI.
- **Passerelle d'Auto-Mise à Jour (24 h) :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure du Répertoire

```text
backend-core-governor/
├── SKILL.md                      # Contrat canonique de la skill et 5 invariants
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── README.fr.md                  # Documentation miroir en français
├── README.ru.md                  # Documentation miroir en russe
├── README.zh.md                  # Documentation miroir en chinois simplifié
├── scripts/
│   ├── backend_engine.py         # Moteur de parité env, anti-mock, couche données et handshake
│   └── check_update.py           # Passerelle de vérification de mise à jour (cache 24 h)
├── assets/                       # Répertoire de cache local et ressources d'exécution
└── references/
    └── REFERENCE.md              # Séparation architecturale, table des règles et schéma handshake
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/backend-core-governor/scripts/check_update.py --soft

# 1. Exécuter l'audit complet ou delta du noyau backend et exporter .agent/backend-ledger.json
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit --mode delta

# 2. Exécuter des audits ciblés ou peupler en toute sécurité les clés manquantes dans .env.example
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-env
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-mocks
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --audit-data
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --sync-env-example

# 3. Inspecter l'état de la passerelle backend et les compteurs du handshake
python3 skills/backend-core-governor/scripts/backend_engine.py --root . --status
```

---

## Installation

```bash
./scripts/install-skill.sh --skill backend-core-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
