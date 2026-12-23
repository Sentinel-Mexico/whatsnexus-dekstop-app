# Artisan Web Design (`artisan-web-design`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Super-skill unificada de diseño web anti-AI-slop con arquetipos opcionales (`--archetype custom`, `--brand-override`), libertad de librería UI/tipografía, presentaciones HTML5 16:9 y conversor `.pptx` blindado contra Zip-Bomb y Zip-Slip (`v1.2.0`).

---

## Resumen

`artisan-web-design` evita interfaces genéricas o repetitivas mediante enrutamiento de arquetipos por giro de negocio (`--deal`), contratos estructurados `DESIGN.md` / `PRODUCT.md`, APIs nativas modernas (`OKLCH`, `light-dark()`, `@container`, subgrid, View Transitions, Popover y `<dialog>`), un cortafuegos de 19 señales anti-IA y auditoría determinista mediante `design_engine.py --lint`.

---

## Capacidades Clave

- **18 Arquetipos Estéticos Curados:** Definidos en [`assets/archetypes.json`](assets/archetypes.json) junto con tokens perceptuales base en [`assets/tokens-base.css`](assets/tokens-base.css).
- **Enrutamiento por Tipo de Negocio (`--deal`):** Resuelve paleta, tipografía, ritmo visual y estructura de hero según el dominio objetivo.
- **Construcción Guiada por Contratos (`--init-contracts`):** Genera especificaciones `DESIGN.md` y `PRODUCT.md` antes de escribir componentes UI.
- **Escáner Determinista Anti-Slop y Legacy (`--lint`):** Detecta clichés de texto, patrones visuales prohibidos y construcciones heredadas en el código fuente.
- **Presentaciones HTML 16:9 y Conversor `.pptx` Stdlib (`--scaffold-slides`, `--convert-pptx`, `--lint-slides`):** Genera decks `1920x1080` sin librerías externas con View Transitions, atajos `G`/`F`/`S`/flechas, exportación PDF (`@media print`), lectura de PowerPoint `.pptx` y auditoría de densidad (60–80 palabras).
- **Guías Bajo Demanda (`--guide`):** Carga únicamente capítulos específicos de `references/` para ahorrar tokens de contexto.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y respaldo offline silencioso.

---

## Estructura de Archivos

```text
artisan-web-design/
├── SKILL.md                              # Contrato canónico YAML y flujo de ejecución
├── README.md                             # Documentación principal en inglés
├── README.es.md                          # Espejo de documentación en español
├── scripts/
│   ├── check_update.py                   # Compuerta de verificación de versión (24 h)
│   └── design_engine.py                  # Motor determinista de arquetipos, contratos y lint
├── assets/
│   ├── archetypes.json                   # 18 arquetipos de diseño web curados
│   └── tokens-base.css                   # Tokens base OKLCH y light-dark()
└── references/
    ├── business-routing-plans.md         # Planes de enrutamiento por tipo de negocio
    ├── design-md-spec.md                 # Especificación de 9 secciones para DESIGN.md
    ├── gates-and-sloplint.md             # 19 señales anti-IA y reglas de sloplint
    ├── modern-web-platform.md            # Manual de APIs web modernas (Baseline)
    └── steer-playbooks.md                # Playbooks tácticos (/bolder, /distill, etc.)
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/artisan-web-design/scripts/check_update.py

# 1. Asignar un arquetipo según tipo de negocio
python3 skills/artisan-web-design/scripts/design_engine.py --deal --kind saas-devtools

# 2. Inicializar contratos DESIGN.md y PRODUCT.md
python3 skills/artisan-web-design/scripts/design_engine.py --init-contracts --target .

# 3. Auditar código fuente contra patrones AI-slop y legacy
python3 skills/artisan-web-design/scripts/design_engine.py --lint --target ./src

# 4. Generar, convertir (.pptx) y auditar presentaciones HTML5 16:9 (1920x1080)
python3 skills/artisan-web-design/scripts/design_engine.py --root . --scaffold-slides --title "Architecture Deck" --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --convert-pptx deck.pptx --output slides.html
python3 skills/artisan-web-design/scripts/design_engine.py --root . --lint-slides slides.html

# 5. Cargar una referencia técnica bajo demanda
python3 skills/artisan-web-design/scripts/design_engine.py --guide --mode modern-web-platform
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill artisan-web-design --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
