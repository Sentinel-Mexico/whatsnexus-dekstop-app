# Arquitecto Universal de Proyectos y Gobernador Grill-Me (`project-architect-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Arquitecto universal de proyectos multi-dispositivo, generador políglota y entrevistador sistemático `grill-me` por árbol de decisiones (`v2.1.0`) con contrato central `.agent/project-blueprint.json` y total libertad de elección del usuario.

---

## Resumen

`project-architect-governor` pone a prueba decisiones arquitectónicas antes de crear carpetas mediante **inspección Codebase-First** (`--inspect`) y **rondas por fronteras** (`--grill-tree`) con Respuestas Recomendadas justificadas, generando estructuras de repositorio adaptadas a 6 tipologías de proyecto, 5 factores de forma y 3 modos de ciclo de vida (`new`, `adaptation`, `integration`).

---

## Capacidades Clave

- **Metodología `grill-me` por Fronteras:** Nunca pregunta lo que el código ya responde (`--inspect`), recorre ramas dependientes del árbol de diseño, separa decisiones *grillable* vs. *ungrillable* y documenta el glosario del dominio en `GLOSSARY.md`.
- **6 Plantillas de Proyecto + 5 Overlays de Dispositivo:** Definidos en [`assets/repo-templates.json`](assets/repo-templates.json) para `website`, `webapp`, `mobile_app`, `desktop_app`, `api_backend` e `hybrid_ecosystem`, más `phone`, `tablet`, `desktop`, `tv` (10-Foot UI D-Pad) y `watch` (OLED vistazo rápido).
- **Handshake Dinámico con Gobernadores:** Detecta `i18n-governor` (`/locale/`) y `theme-style-governor` (`/<styles|themes>/` + hojas CSS por dispositivo) e invoca su configuración automática en `--scaffold`.
- **Doctor Arquitectónico (`--doctor`):** Verifica ramas `main`/`dev`, carpetas obligatorias `/src/{img,video,audio,icons}/` y `/locale/`, artefactos raíz y `.agent/project-blueprint.json`.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
project-architect-governor/
├── SKILL.md                      # Contrato canónico Grill-Me y scaffolding
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── architect_engine.py       # Motor de inspección, grill-tree, scaffolding y doctor
│   └── check_update.py           # Compuerta de verificación de versión (24 h)
├── assets/
│   └── repo-templates.json       # 6 plantillas de proyecto, 5 overlays y preguntas grill
└── references/
    └── REFERENCE.md              # Árbol multi-dispositivo y matriz de factores de forma
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/project-architect-governor/scripts/check_update.py

# 1. Inspección Codebase-First del workspace y gobernadores detectados
python3 skills/project-architect-governor/scripts/architect_engine.py --inspect

# 2. Generar frontera dinámica Grill-Me por tipo de proyecto y dispositivos
python3 skills/project-architect-governor/scripts/architect_engine.py --grill-tree \
  --mode new --type webapp --devices "phone,tablet,desktop,tv,watch"

# 3. Aplicar plantilla + overlays de dispositivo + handshake con i18n/theme-style
python3 skills/project-architect-governor/scripts/architect_engine.py --scaffold \
  --mode new --type webapp --devices "desktop,phone" --primary-lang es --target-langs "en,pt"

# 4. Auditar cumplimiento arquitectónico contra .agent/project-blueprint.json
python3 skills/project-architect-governor/scripts/architect_engine.py --doctor
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill project-architect-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
