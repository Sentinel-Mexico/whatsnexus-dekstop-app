# Gobernador Universal de Temas, Estilos y Responsividad (`theme-style-governor`)

[![Version](https://img.shields.io/badge/version-2.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador universal de arquitectura visual, Design Tokens W3C, `--theme-policy` seleccionable (`dual-os | dark-only | light-only | multi-theme`), **blindaje 100% responsivo** y **escudo de fluidez 60fps Zero-CLS agnóstico a librería y estética** (`v2.2.0`).

---

## Resumen

`theme-style-governor` centraliza todos los estilos en una única carpeta maestra elegida por el usuario (`/styles/` o `/themes/`), organizada en 7 subcarpetas especializadas (`tokens/`, `themes/`, `base/`, `layouts/`, `components/`, `utilities/`, `adapters/`) y un punto de entrada `index.css` con `@layer`. Limita los modos exclusivamente a `light.json` y `dark.json`, detecta automáticamente el tema del sistema operativo (`system` por defecto) hasta cambio manual del usuario, prohíbe estilos quemados y bloquea errores responsivos.

---

## Capacidades Clave

- **Carpeta Maestra y 7 Subcarpetas (`--configure`):** Provisiona `/styles/` o `/themes/` desde [`assets/themes-presets.json`](assets/themes-presets.json) (`light` y `dark` únicamente).
- **Auto-Detección del Sistema Operativo (`--compile`):** Genera `@media (prefers-color-scheme: dark)` en `base/variables.css`, guardia zero-FOUC `adapters/fouc-guard.js` y controlador reactivo `adapters/theme-switcher.ts`.
- **Blindaje 100% Responsivo (`layouts/responsive.css`):** Incluye breakpoints `320px–4K`, protección notch `env(safe-area-inset-*)`, áreas táctiles de `44x44px` (`2.75rem`) vía `@media (pointer: coarse)`, `.table-responsive` y prevención de desborde i18n.
- **Escáneres Deterministas (`--scan-hardcoded`, `--scan-responsive`, `--scan-motion`):** Bloquea colores `#hex`/`rgb()` quemados, estilos inline, paletas Tailwind crudas, falta de `<meta name="viewport">`, anchos fijos (`>320px`), `100vh`/`100vw`, tablas sin contenedor, `transition: all`, animaciones CPU de layout, duraciones lentas (`>=400ms`), easing `linear` y saltos CLS en `<img>`.
- **Escudo 60fps Agnóstico a Estética (`utilities/animations.css`):** Aislamiento GPU (`.gpu-layer`), entradas `@starting-style` (`.motion-enter`), respuesta táctil (`--scale-press`), esqueletos `.skeleton-box` (`contain: layout paint`) y `prefers-reduced-motion` sin imponer Material Design ni librerías fijas.
- **Compuerta de Auditoría Completa (`--audit`):** Valida paridad 100% entre `light` y `dark`, contraste WCAG AA (`>= 4.5:1`), cero estilos quemados, 100% cumplimiento responsivo y fluidez UX a 60fps.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline.

---

## Estructura de Archivos

```text
theme-style-governor/
├── SKILL.md                      # Contrato canónico YAML y las 6 invariantes
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── theme_manager.py          # Motor configurador, compilador y auditor responsivo
├── assets/
│   └── themes-presets.json       # Presets oficiales light (Alabaster Crisp) y dark (Carbon Slate)
└── references/
    └── REFERENCE.md              # Mapa de 7 subcarpetas, detección de SO y reglas de escaneo
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/theme-style-governor/scripts/check_update.py

# 1. Listar presets oficiales light y dark
python3 skills/theme-style-governor/scripts/theme_manager.py --list-themes

# 2. Configurar carpeta maestra ('styles' o 'themes'), modos y tema de referencia
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name styles --modes both --primary dark

# 3. Normalizar hojas CSS dispersas y auditar estilos quemados, responsividad y fluidez 60fps
python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion

# 4. Ejecutar compuerta completa de auditoría (exit 0 solo en estado 'synced')
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill theme-style-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
