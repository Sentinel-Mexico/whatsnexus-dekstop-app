# Gobernador de Sincronización del Clúster (`cluster-sync-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Auditor de colisiones semánticas, paridad documental bilingüe EN/ES y reconciliador determinista del catálogo del clúster (`v1.1.0`) entre `skills/*/SKILL.md`, `scripts/check_update.py`, `catalog.json` y todos los READMEs.

---

## Capacidades Clave

- **Reconciliación Automática (`--reconcile-catalog --auto-fix`):** Audita y corrige inconsistencias de versión entre `SKILL.md`, `check_update.py` y `catalog.json`.
- **Paridad Documental Bilingüe (`--verify-bilingual-docs`):** Valida tablas EN/ES, badges de versión por skill, selectores de idioma y enlaces localizados sin apuntar por error a índices en otro idioma.
- **Auditoría de Colisiones Semánticas (`--audit-triggers`):** Calcula similitud Jaccard por pares entre las descripciones de activación de todas las skills para evitar disparos ambiguos.
- **Cero Dependencias Externas:** Implementado 100% con la biblioteca estándar de Python 3.10+.

---

## Uso CLI

```bash
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --reconcile-catalog --auto-fix
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --verify-bilingual-docs
python3 skills/cluster-sync-governor/scripts/cluster_sync_engine.py --root . --audit-triggers
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
