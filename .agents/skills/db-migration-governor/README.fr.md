# Gouverneur de Migrations BD (`db-migration-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Catégorie](https://img.shields.io/badge/Cat%C3%A9gorie-arquitectura-0EA5E9?style=for-the-badge)](../README.fr.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Analyseur déterministe de différences de schémas de bases de données, pare-feu de sécurité DDL *zero-downtime* et compilateur de migrations exécutables idempotentes (`v1.1.0`) couvrant **12 moteurs SQL et NoSQL** avec stratégies sélectionnables `id_strategy`, `delete_policy` et `tenancy_policy`.

---

## Aperçu

`db-migration-governor` élimine la dérive silencieuse des schémas, les erreurs DDL génératrices de verrous et l'oubli des scripts de migration pendant le vibecoding. Il extrait les tables depuis Prisma (`schema.prisma`), Drizzle (`pgTable`/`mysqlTable`/`sqliteTable`), les ORM Python (SQLAlchemy/SQLModel/Django) et les fichiers `.sql` bruts vers `.agent/db-schema-ledger.json`, audite 10 règles déterministes de sécurité des données et de disponibilité continue (*zero-downtime*), et compile des scripts SQL complets `UP` + `ROLLBACK` prêts à être intégrés directement dans la réponse finale de l'agent (`Clarity Override`).

---

## Capacités Clés

- **Découverte Polyglotte de Schémas et Diff O(Delta) (`--audit`) :** Analyse Prisma, Drizzle, les ORM Python et les fichiers DDL SQL sans saturer la fenêtre de contexte du LLM.
- **Livraison Obligatoire de SQL Exécutable (`--compile-sql`) :** Génère des scripts SQL `UP` et `DOWN` horodatés, idempotents et transactionnels dans `.agent/migrations/`, accompagnés d'un bloc `delivery_markdown` structuré.
- **Pare-feu de Sécurité des Données et Zero-Downtime à 10 Règles :** Bloque les `DROP`/`TRUNCATE` non approuvés, les URI de connexion contenant des identifiants en dur, l'interpolation brute de chaînes SQL (`CWE-89`), `ADD COLUMN ... NOT NULL` sans `DEFAULT`, les colonnes `password`/PII en clair, les tables sans clé primaire, les `DELETE`/`UPDATE` non bornés sans `WHERE`, les clés étrangères non indexées, les oublis de filtrage *soft-delete*/*tenant* et la création d'index non concurrente.
- **Registre de Requêtes Vérifiées (`--register-query`) :** Stocke des modèles de requêtes SQL paramétrées dans `.agent/db-schema-ledger.json` tout en rejetant les requêtes interpolées.
- **Passerelle d'Auto-Mise à Jour (24 h) :** Inclut [`scripts/check_update.py`](scripts/check_update.py) avec mise en cache locale et repli hors ligne silencieux.

---

## Structure du Répertoire

```text
db-migration-governor/
├── SKILL.md                      # Contrat canonique de la skill et règle de livraison SQL obligatoire
├── README.md                     # Documentation principale en anglais
├── README.es.md                  # Documentation miroir en espagnol
├── README.fr.md                  # Documentation miroir en français
├── README.ru.md                  # Documentation miroir en russe
├── README.zh.md                  # Documentation miroir en chinois simplifié
├── scripts/
│   ├── check_update.py           # Passerelle de vérification de mise à jour (cache 24 h)
│   └── db_migration_engine.py    # Analyseur polyglotte, auditeur à 10 règles et compilateur SQL
├── assets/                       # Répertoire de cache local et ressources d'exécution
└── references/
    └── REFERENCE.md              # Guide Expand-Backfill-Contract et matrice des 10 règles
```

---

## Utilisation et Commandes CLI

```bash
# 0. Vérifier les mises à jour de la skill (Étape 0)
python3 skills/db-migration-governor/scripts/check_update.py --soft

# 1. Découvrir les schémas ORM/SQL, calculer le delta par rapport au ledger et exécuter les 10 règles de sécurité
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --audit

# 2. Compiler des scripts SQL idempotents UP + ROLLBACK pour les changements détectés
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --compile-sql --dialect postgresql --name "add_user_audit_columns"

# 3. Enregistrer une requête paramétrée vérifiée et consulter l'état du ledger
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . \
  --register-query --id "fetch_active_tenant_users" \
  --sql "SELECT id, email, role FROM users WHERE tenant_id = $1 AND deleted_at IS NULL LIMIT 50;"
python3 skills/db-migration-governor/scripts/db_migration_engine.py --root . --status
```

---

## Installation

```bash
./scripts/install-skill.sh --skill db-migration-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catalogue des Skills](../README.fr.md) · [Racine du Cluster](../../README.fr.md) · [Contrat (`SKILL.md`)](SKILL.md)
