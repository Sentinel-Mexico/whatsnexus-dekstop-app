# Playbooks Tácticos de Iteración (`Steer`, `Review` & `Modernize`)

Comandos heredados de `pbakaus/impeccable` y ampliados con `/modernize` (`GoogleChrome/modern-web-guidance`) y limpieza de copywriting anti-IA.

---

## 1. Comandos de Dirección Visual (`Steer`)

- **`/bolder`**: Aumenta contraste tipográfico (escala Display `clamp()`), acento OKLCH y presencia del foco visual del Hero sin añadir glows ni tarjetas.
- **`/quieter`**: Reduce ruido visual, elimina bordes redundantes, amplía aire entre bloques y baja croma de acentos manteniendo contraste AA.
- **`/distill`**: Recorta prosa hasta respetar el techo de `60–80` palabras por pantalla y elimina módulos redundantes o filas de 3 tarjetas con icono.
- **`/colorize`**: Migra colores hex/RGB heredados a `oklch()`, `light-dark()` y `color-mix(in oklch, ...)` verificando `chroma >= 0.005` y contraste.
- **`/typeset`**: Reemplaza fuentes quemadas (`Inter`, `Instrument Serif`, `Roboto`, `Poppins`) por el par del arquetipo, aplica `text-wrap: balance/pretty` y elimina cursivas sueltas en `h1`/`h2`.
- **`/layout`**: Reemplaza grids frágiles por `@container` + `subgrid`, fija `100dvh` y `overflow-x: clip`, y garantiza simetría izquierda/derecha.
- **`/animate`**: Sustituye animaciones JS manuales por `@starting-style`, `transition-behavior: allow-discrete`, `interpolate-size: allow-keywords` o View Transitions respetando `prefers-reduced-motion`.
- **`/delight`**: Añade un único detalle táctil o estado interactivo memorable propio del giro (p. ej. micro-interacción de `-2px` o vista viva del producto) sin caer en destellos `✨`.
- **`/overdrive`**: Activa el máximo presupuesto visual permitido **solo** en giros `software`, `tech` o `gaming` (hasta 1 escena/shader WebGL controlado y HUD vivo).

---

## 2. Comandos de Revisión y Modernización (`Review` & `Modernize`)

- **`/polish`**: Afinación final de alineaciones subgrid, espaciados ópticos, estados `:hover`/`:focus-visible` y revisión visual `1280x800` + `1440x900`.
- **`/harden`**: Endurece formularios (`:user-invalid`, `field-sizing: content`), estados vacíos/error, textos largos (`overflow-wrap: anywhere`) y accesibilidad (`inert`, contraste).
- **`/clarify`**: Reescribe todo el copy eliminando las señales anti-IA: flechas en botones, puntitos (`·`), palabras `"silencioso"` / `"real"` / `"sin esfuerzo"`, eslóganes de dos palabras y métricas sin fuente.
- **`/adapt`**: Ajusta la interfaz a móvil, tablet y escritorio sin barras horizontales usando `@container` y unidades fluidas.
- **`/optimize`**: Audita LCP (`fetchpriority="high"`, dimensiones explícitas), `content-visibility: auto` e INP (`scheduler.yield()`).
- **`/critique`**: Ejecuta evaluación `P-H-E-S-R-V` detallada señalando el punto más débil (`weakest`) y propone 3 mejoras concretas antes de editar.
- **`/audit`**: Corre `python3 scripts/design_engine.py --lint --target <ruta>` y entrega un plan priorizado por `FLOOR` -> `REFLEX` -> `MODERN-WEB`.
- **`/modernize`**: Ejecuta `--lint` filtrando hallazgos `MWG-*` y migra modales a `<dialog>`/`popover`, acordeones a `<details name>`, tooltips a Anchor Positioning y listeners de scroll a Scroll-Driven Animations.
