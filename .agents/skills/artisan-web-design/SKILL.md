---
name: artisan-web-design
description: "Unified anti-AI-slop web design, art direction, copywriting firewall, and modern web platform engineering skill (v1.2.0) fusing Impeccable, Hallmark, Taste-Skill, Awesome-DESIGN.md, GoogleChrome/modern-web-guidance, frontend-slides, and the 19 Anti-AI Web Signals firewall. Supports optional archetypes (--archetype custom, --brand-override) for full UI library/font/palette freedom, OKLCH/modern Web APIs, Hero-first builds, P-H-E-S-R-V critiques, hardened .pptx Zip-Bomb/Zip-Slip conversion, 16:9 HTML slide decks, and --lint/--lint-slides."
license: MIT
compatibility: Universal (Python 3.10+, Modern HTML5/CSS3/JS, React, Next.js, Astro, Vue, Svelte, Tailwind, MUI, Chakra, DaisyUI, Bootstrap)
metadata:
  author: "Sentinel Mexico"
  version: "1.2.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/artisan-web-design"
allowed-tools: Bash(python3:*) Read Write
---

# Artisan Web Design · Flujo Determinista de Producción

Super-skill unificada para diseño web artesanal, ingeniería moderna nativa y prevención determinista de *AI slop*. Toda la lógica repetitiva vive en `scripts/` y las guías extensas se cargan bajo demanda desde `references/`.

---

## Stage 0: Version Freshness Gate (Auto-Actualización)

Antes de iniciar cualquier diseño o auditoría, ejecuta:

```bash
python3 scripts/check_update.py
```

- Si devuelve `"update_available": true`, detente y pregunta al usuario si desea actualizar la skill (`v<latest_version>` disponible frente a `v<current_version>`).
- Si devuelve `"update_available": false`, continúa de inmediato al Stage 1.

---

## Stage 1: Pre-Flight, Giro de Negocio y Verificación de Hechos

1. **Clasificar el giro (`--kind`)** usando la matriz de `references/business-routing-plans.md`:
   - `software` | `gaming` | `tech` | `product` | `service` | `place`
2. **Detectar stack objetivo**:
   - Proyecto nuevo: HTML5 semántico + CSS Moderno Nativo (`@layer`, `@scope`, `oklch()`, `light-dark()`, `@container`, `subgrid`) partiendo de `assets/tokens-base.css`.
   - Proyecto existente: adaptarse al framework presente (`React`, `Next.js`, `Astro`, `Vue`, `Svelte` o `Tailwind` mapeado a variables CSS semánticas en `:root`).
3. **Verdad del negocio (`PRODUCT.md`)**:
   - Lee `PRODUCT.md` y `DESIGN.md` si ya existen en la raíz del proyecto.
   - **Prohibición estricta (No Fake Facts)**: jamás inventes métricas (`+300%`, `10k+`, `99.9% uptime`, `10x`), testimonios, teléfonos ni direcciones con número exterior que no estén declarados en `PRODUCT.md`.

---

## Stage 2: Dirección de Arte Opcional, Libertad Estética y Contratos (`DESIGN.md` & `PRODUCT.md`)

**Los 18 arquetipos de `assets/archetypes.json` son sugerencias opcionales, nunca imposiciones.** El usuario tiene libertad total de elegir:
- Cualquier estética, librería UI (`Tailwind`, `Shadcn/Radix`, `MUI`, `Chakra`, `DaisyUI`, `Bootstrap`, CSS nativo, etc.), referencias visuales propias o cualquier tipografía/paleta (incluyendo *Inter*, *Roboto*, *Poppins* si forman parte de su marca).
- Usa `--archetype custom` y/o `--brand-override` (o define `design_preferences.brand_override: true` en `.agent/project-blueprint.json`):

```bash
# Modo 1: Elegir inspiración entre propuestas opcionales
python3 scripts/design_engine.py --deal --kind <kind> --mode proposals

# Modo 2: Identidad propia o librería UI elegida por el usuario (--archetype custom --brand-override)
python3 scripts/design_engine.py --init-contracts --archetype custom --brand-override \
  --ui-library "<Tailwind|MUI|Chakra|CSS|...>" --custom-fonts "Inter, sans-serif" --kind <kind> --primary-action "<CTA>"
```

En modo `--brand-override` (o si `.agent/project-blueprint.json` / `DESIGN.md` declara `brand_override: true`), `--lint` desactiva restricciones de fuentes/paletas predefinidas y audita únicamente calidad técnica (accesibilidad `:focus-visible`/`prefers-reduced-motion`, responsividad, ausencia de texto truncado y rendimiento LCP/INP). Para `.pptx`, `extract_pptx_slides_stdlib()` bloquea archivos >30 MB descomprimidos (Zip-Bomb) y path traversal en medios (Zip-Slip).

---

## Stage 3: Crítica Pre-Emisión (`P-H-E-S-R-V`), Copy Firewall y Hero-First

1. **Crítica `P-H-E-S-R-V` obligatoria**: evalúa el diseño del `1` al `5` en *Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety* (ninguna calificación `< 3`) y estampa el sello como **primer comentario** del CSS principal:
   ```css
   /* Artisan · pre-emit critique: P5 H4 E5 S4 R5 V4 · weakest: S, replaced generic metrics with live interactive product frame */
   ```
2. **Cortafuegos de Copywriting Anti-IA** (ver `references/gates-and-sloplint.md`):
   - Cero flechas (`→`, `->`, `&rarr;`) repetidas en múltiples botones.
   - Cero puntitos medios entre palabras (`Rápido · Seguro · Escalable`).
   - Cero léxico delator: `"silencioso"`, `"silenciosamente"`, `"quietly"`, `"resultados reales"`, `"impacto real"`, `"para equipos reales"`, `"sin esfuerzo"`, `"effortless"`, `"seamlessly"`, `"revoluciona"`.
   - Cero eslóganes de dos palabras separados por punto (`"Piensa rápido. Construye mejor."`).
   - Cero iconos o emojis de destellos (`✨`, `sparkles`, `magic-wand`).
3. **Construcción Hero-First (`1280x800`)**:
   - Sin píldora promocional (`Nuevo`, `v2.0`, `Beta`) encima del `<h1>`.
   - Sin punto verde parpadeante (`Disponible ahora`) ni resplandores borrosos (`filter: blur` grande) o gradientes púrpura-azul tras el Hero.
   - Sin cursiva ni color aislado sobre una sola palabra dentro del `<h1>`/`<h2>`.
   - **Gate 44b**: A `1280x800` deben verse sin scroll el `<h1>` (`text-wrap: balance`), subtítulo de 1 frase, CTA primario y visual protagonista (`fetchpriority="high"`, nunca `loading="lazy"`).

---

## Stage 4: Ensamblaje bajo las 9 House Rules y Plataforma Web Moderna

1. **9 House Rules**:
   - 1 sección por pantalla (`1440x900`), Hero con `min-block-size: 100dvh` (nunca `100vh`), `html, body { overflow-x: clip; }` y márgenes izquierdo/derecho simétricos.
   - Techo de `60–80` palabras de prosa corrida por ventana y máximo 2 bloques de texto antes del CTA del Hero.
   - Cero `<figcaption>` bajo imágenes (créditos en una sola línea en `<footer>`).
   - Cero tarjetas dentro de tarjetas (`.card` anidado), cero filas de 3 tarjetas con icono superior, cero secciones `01, 02, 03` genéricas, cero `border-left >= 3px` de color y cero fundidos repetitivos al hacer scroll.
   - **Presupuesto de efectos (`HOUSE-8`)**: `place`, `service` y `product` tienen prohibidos WebGL, shaders y dark-mode por defecto; `software`, `gaming` y `tech` permiten hasta 1 shader/escena (máx. 4 contextos WebGL) y exigen UI real del producto en HTML.
2. **APIs Nativas Modernas** (consulta `python3 scripts/design_engine.py --guide <tema>` o `references/modern-web-platform.md`):
   - Modales/drawers con `<dialog>` o `popover` + Invoker Commands (`commandfor`/`command`) y `@starting-style` + `transition-behavior: allow-discrete`.
   - Acordeones con `<details name="...">` + `::details-content` + `interpolate-size: allow-keywords`.
   - Tooltips/popovers con CSS Anchor Positioning (`anchor-name`, `position-anchor`, `position-area`).
   - Layouts con `@container` + `subgrid`; formularios con `field-sizing: content` y `:user-invalid`.
   - Rendimiento y accesibilidad: `content-visibility: auto`, `scheduler.yield()`, `:focus-visible`, `inert` y `@media (prefers-reduced-motion: reduce)`.

---

## Stage 5: Verificación Determinista Obligatoria (`Sloplint + 19-Signals + Legacy-Scan`)

Ejecuta siempre antes de dar por terminada cualquier pantalla o auditoría:

```bash
python3 scripts/design_engine.py --lint --target <ruta>
```

- Si `floor_fails`, `reflex_unanswered` o `modern_web_issues` no están vacíos (`"status": "FAIL"`, código de salida `1`):
  - Repara cada hallazgo de forma localizada.
  - Para excepciones legítimas en compuertas `REFLEX`, documenta un waiver explícito: `/* Artisan · waive GATE-ID · evidencia · razón */`.
  - Vuelve a ejecutar `--lint` hasta obtener `"status": "PASS"` (máximo 3 iteraciones).

---

## Stage 6: Comandos Tácticos (`Steer`, `Review` & `Modernize`)

Cuando el usuario invoque un comando táctico (`/bolder`, `/quieter`, `/distill`, `/colorize`, `/typeset`, `/layout`, `/animate`, `/delight`, `/overdrive`, `/polish`, `/harden`, `/clarify`, `/adapt`, `/optimize`, `/critique`, `/audit`, `/modernize`), lee `references/steer-playbooks.md` (y `references/modern-web-platform.md` para `/modernize`), ejecuta el ajuste y valida de nuevo con `--lint`.

---

## Stage 7: Native 16:9 HTML Presentations & PowerPoint Conversion (`frontend-slides` Mode)

1. **Zero-Dependency Fixed 16:9 Stage (`1920x1080`):**
   - When asked to build a slide deck, pitch deck, keynote, or convert a `.pptx` file, **never** import external presentation frameworks (no Reveal.js, Swiper, or CDN scripts).
   - Use the fixed `1920x1080` (`16:9`) virtual stage scaled proportionally via `--slide-scale: min(calc(100vw / 1920), calc(100vh / 1080))` with `overflow: hidden` per slide.
2. **Visual Style Discovery & Archetype Pairing:**
   - Apply the user's visual references or one of the 18 curated archetypes (`DESIGN.md` tokens, `oklch()` palettes, asymmetric grids, and native `document.startViewTransition()` slide changes).
3. **Cognitive Density & Slide Craft Rules (`--lint-slides`):**
   - **60–80 Words Max per Slide:** Split dense prose into sequential visual slides, large typographic callouts, or comparison grids.
   - **Keyboard, Overview & Print-to-PDF Parity:** Every deck supports `ArrowRight`/`ArrowLeft`/`Space` navigation, `G` overview grid mode, `F` fullscreen, `S` speaker notes drawer, and `@media print` (`@page { size: 1920px 1080px; margin: 0; }`).
4. **CLI Commands for Slides & `.pptx` Conversion:**
   ```bash
   # Scaffold a zero-dependency 16:9 (1920x1080) native HTML presentation
   python3 skills/artisan-web-design/scripts/design_engine.py --root . \
     --scaffold-slides --title "Sentinel Architecture Deck" --output public/slides.html

   # Convert a PowerPoint (.pptx) file into a native 16:9 HTML deck (extracts slides, notes & media)
   python3 skills/artisan-web-design/scripts/design_engine.py --root . \
     --convert-pptx docs/presentation.pptx --output public/slides.html

   # Audit an HTML slide deck for 1920x1080 stage invariants, <=80 words/slide & zero dependencies
   python3 skills/artisan-web-design/scripts/design_engine.py --root . \
     --lint-slides public/slides.html
   ```
