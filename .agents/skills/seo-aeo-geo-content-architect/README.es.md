# Arquitecto de Contenidos SEO, AEO y GEO (`seo-aeo-geo-content-architect`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-contenido-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Arquitecto SEO, AEO y GEO con política de visibilidad seleccionable (`--visibility-policy`), respeto a voz de marca (`--tone-profile`), validación JSON-LD `@graph` y gobernanza de crawlers (`v1.1.0`).

---

## Resumen

`seo-aeo-geo-content-architect` gobierna la redacción, estructura y marcado semántico de páginas Home, landings de servicio/producto, páginas pilar, artículos de blog y casos de estudio para posicionar tanto en Google y fragmentos destacados / AI Overviews como en ChatGPT, Perplexity, Gemini y Claude.

---

## Capacidades Clave

- **Linter de Chunking RAG y GEO-Bench (`--lint`):** Audita jerarquía de encabezados, densidad de entidades verificables, respuestas directas y reglas sintácticas E-E-A-T 2.0.
- **Validador JSON-LD `@graph` (`--validate-schema`):** Verifica entidades Schema.org interconectadas basadas en [`assets/jsonld-graph-template.json`](assets/jsonld-graph-template.json) y [`references/schema-graph-spec.md`](references/schema-graph-spec.md).
- **Gobernanza de Bots de IA y `llms.txt` (`--governance`):** Evalúa reglas de `robots.txt` para bots de recuperación vs. entrenamiento y preparación de `llms.txt`.
- **Matrices por Motor Generativo:** Documentación especializada en [`references/engine-adaptation-matrix.md`](references/engine-adaptation-matrix.md) y [`assets/output-blueprint.md`](assets/output-blueprint.md).
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
seo-aeo-geo-content-architect/
├── SKILL.md                              # Contrato canónico YAML y criterios de activación
├── README.md                             # Documentación principal en inglés
├── README.es.md                          # Espejo de documentación en español
├── scripts/
│   ├── check_update.py                   # Compuerta de verificación de versión (24 h)
│   └── seo_geo_aeo_engine.py             # Motor de lint editorial, JSON-LD y gobernanza
├── assets/
│   ├── jsonld-graph-template.json        # Plantilla Schema.org @graph interconectada
│   └── output-blueprint.md               # Blueprint de entregable editorial estructurado
└── references/
    ├── engine-adaptation-matrix.md       # Matriz de optimización por motor (Google, ChatGPT, Perplexity, etc.)
    ├── geo-eeat-syntactic-rules.md       # Reglas sintácticas RAG y E-E-A-T 2.0
    └── schema-graph-spec.md              # Especificación técnica de nodos JSON-LD @graph
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/seo-aeo-geo-content-architect/scripts/check_update.py

# 1. Auditar contenido Markdown/HTML bajo estándares SEO, AEO y GEO
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --lint --file ruta/a/pagina.md

# 2. Validar marcado estructurado JSON-LD @graph
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --validate-schema --file ruta/a/schema.json

# 3. Revisar gobernanza robots.txt y llms.txt de un sitio
python3 skills/seo-aeo-geo-content-architect/scripts/seo_geo_aeo_engine.py --governance --domain https://example.com
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill seo-aeo-geo-content-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
