# Architecte API, MCP et CLI (`api-mcp-cli-architect`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Catégorie](https://img.shields.io/badge/Cat%C3%A9gorie-arquitectura-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Architecte de transport hexagonal déterministe et polyglotte (`--lang python|ts|js|go|rust`), générateur orienté sécurité (`--scaffold-suite` / `--scaffold`), auditeur de protocole à 21 règles, routeur de documentation externe `/llms.txt`/`.md` (`--reach-doc`) et moteur de découverte des clients MCP manquants (`--check-mcp-reach`) (`v1.2.0`).

---

## Aperçu

`api-mcp-cli-architect` prévient la fragmentation des endpoints, l'empoisonnement MCP dissimulé, les wrappers CLI non sécurisés et les fuites d'injection de prompt via HTML brut lors du vibecoding. Il consomme les services de domaine vérifiés depuis `.agent/backend-ledger.json`, centralise les invariants de sécurité dans `contracts.py` / `contracts.ts`, audite les 3 supports de transport (*Risk Score* `0–100` dans `.agent/interface-ledger.json`), assainit les documentations externes dans `.agent/recovery-vault/` et génère des configurations `.mcp.json` pré-durcies pour les capacités manquantes.

---

## Capacités Clés

- **Suite de Transport Hexagonale Unifiée (`--scaffold-suite`) :** Génère des modules cohérents `contracts`, `api_router`, `mcp_server` et `cli_main` (Python ou TypeScript) connectés à `.agent/backend-ledger.json`.
- **Bouclier de Sécurité 21 Règles API, MCP et CLI (`--audit`) :** Audite les gardes d'authentification, le SSRF, les erreurs RFC 9457, la pureté `stdio` MCP, l'empoisonnement AutoMalTool/RTL, `AML.T0086`, `CVE-2025-6514`, l'interdiction de `shell=True` CLI, `build_sanitized_env()`, `--dry-run`, `--timeout` et `--json`.
- **Accès et Assainissement de Docs Externes (`--reach-doc`) :** Route via les miroirs `.md` et `/llms.txt` (avec vérifications SSRF et prise en charge de `SENTINEL_ABCT_TOKEN` pour `docs.bysentinel.dev`), supprime les scripts/Unicode/injections de prompt et enregistre des synthèses assainies dans `.agent/recovery-vault/`.
- **Découverte des Clients MCP Manquants (`--check-mcp-reach --intent`) :** Audite `.mcp.json` à la recherche de lacunes fonctionnelles (`browser-automation`, `live-docs`, `web-research`, `database`, `repository`, `observability`) et émet des configurations `.mcp.json` épinglées et sans secrets.
- **Passerelle d'Auto-Mise à Jour (24 h) :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure du Répertoire

```text
api-mcp-cli-architect/
├── SKILL.md                      # Contrat canonique de la skill et invariants de transport
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── README.fr.md                  # Documentation miroir en français
├── README.ru.md                  # Documentation miroir en russe
├── README.zh.md                  # Documentation miroir en chinois simplifié
├── scripts/
│   ├── check_update.py           # Passerelle de vérification de mise à jour (cache 24 h)
│   └── interface_engine.py       # Générateur hexagonal et auditeur de sécurité à 21 règles
├── assets/                       # Répertoire de cache local et ressources d'exécution
└── references/
    └── REFERENCE.md              # Diagramme d'architecture hexagonale et matrice des 21 règles
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/api-mcp-cli-architect/scripts/check_update.py --soft

# 1. Exécuter un audit complet ou delta à 21 règles sur API, MCP (.mcp.json + serveurs) et CLI
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit --mode delta
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --status

# 2. Générer une suite de transport hexagonale unifiée en 4 fichiers (Python ou TypeScript)
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold-suite python --name "core-gateway" --output-dir src/interfaces

# 3. Générer des adaptateurs individuels durcis
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold mcp-ts --name "billing-mcp" --output src/interfaces/mcp_server.ts

# 4. Accès sécurisé aux docs externes et découverte des clients MCP manquants
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --reach-doc "https://docs.bysentinel.dev"
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --check-mcp-reach --intent "browser-automation"
```

---

## Installation

```bash
./scripts/install-skill.sh --skill api-mcp-cli-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
