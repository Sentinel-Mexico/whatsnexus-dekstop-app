# Plataforma Web Moderna (GoogleChrome/modern-web-guidance)

Patrones nativos Baseline y Cutting-Edge para reemplazar JavaScript heredado por capacidades nativas del navegador. Usa `python3 scripts/design_engine.py --guide <tema>` para extraer cualquier sección.

---

<!-- GUIDE:view-transitions -->
## 1. `view-transitions`: Transiciones de Vista Nativas

- **Uso**: Transiciones entre vistas MPA (`@view-transition { navigation: auto; }`) o cambios de estado SPA con `document.startViewTransition()`.
- **Regla**: Mantén duraciones cortas (`180ms–260ms`) y respeta `prefers-reduced-motion: reduce`.

```css
@view-transition {
  navigation: auto;
}

::view-transition-old(root),
::view-transition-new(root) {
  animation-duration: 220ms;
  animation-timing-function: cubic-bezier(0.22, 1, 0.36, 1);
}

.hero-card {
  view-transition-name: hero-frame;
}
```
<!-- END-GUIDE:view-transitions -->

---

<!-- GUIDE:anchor-positioning -->
## 2. `anchor-positioning`: Tooltips y Menús sin Librerías JS

- **Uso**: Reemplaza `Floating UI` o cálculos con `getBoundingClientRect()` combinando `popover="hint"` con `anchor-name`, `position-anchor` y `position-area`.

```css
.trigger-btn {
  anchor-name: --info-trigger;
}

.hint-popover {
  position-anchor: --info-trigger;
  position-area: block-end span-inline-end;
  position-try-fallbacks: flip-block, flip-inline;
  margin-block-start: 0.5rem;
}
```
<!-- END-GUIDE:anchor-positioning -->

---

<!-- GUIDE:popover-dialog -->
## 3. `popover-dialog`: Modales, Drawers y Acordeones Nativos

- **Uso**: `<dialog>` para modales bloqueantes (`showModal()` o Invoker Commands `commandfor`/`command="show-modal"`), `popover` para menús no modales y `<details name="...">` para acordeones exclusivos.

```html
<button type="button" commandfor="detalle-dialog" command="show-modal">Abrir detalle</button>

<dialog id="detalle-dialog" closedby="any">
  <h2>Especificación técnica</h2>
  <button type="button" commandfor="detalle-dialog" command="close">Cerrar</button>
</dialog>

<details name="faq-grupo">
  <summary>¿Cómo funciona?</summary>
  <p>Contenido desplegable nativo animado con ::details-content.</p>
</details>
```

```css
dialog,
[popover] {
  opacity: 0;
  transition: opacity 220ms ease, display 220ms allow-discrete, overlay 220ms allow-discrete;
}

dialog[open],
[popover]:popover-open {
  opacity: 1;
}

@starting-style {
  dialog[open],
  [popover]:popover-open {
    opacity: 0;
  }
}

html { interpolate-size: allow-keywords; }
details::details-content {
  block-size: 0;
  overflow: hidden;
  transition: block-size 240ms ease, content-visibility 240ms allow-discrete;
}
details[open]::details-content { block-size: auto; }
```
<!-- END-GUIDE:popover-dialog -->

---

<!-- GUIDE:scroll-driven-animations -->
## 4. `scroll-driven-animations`: Animaciones Vinculadas al Scroll sin Listeners JS

- **Uso**: Sustituye `window.addEventListener('scroll', ...)` por `animation-timeline: scroll()` o `view()`.
- **Guardrail**: Prohibido usar esto para aplicar el mismo `fade-in + translateY` genérico a todas las secciones (Señal 19). Úsalo únicamente en indicadores de lectura o momentos visuales específicos en `tech/software/gaming`.

```css
.reading-progress {
  position: sticky;
  inset-block-start: 0;
  block-size: 2px;
  background: var(--accent-primary);
  transform-origin: inline-start;
  animation: progress-grow linear both;
  animation-timeline: scroll(root block);
}

@keyframes progress-grow {
  from { transform: scaleX(0); }
  to { transform: scaleX(1); }
}
```
<!-- END-GUIDE:scroll-driven-animations -->

---

<!-- GUIDE:container-subgrid -->
## 5. `container-subgrid`: Layouts Modulares sin `ResizeObserver`

- **Uso**: Combina `@container` para adaptación por contenedor con `grid-template-rows: subgrid` para alinear filas hermanas sin JS.

```css
.feature-region {
  container-type: inline-size;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
  gap: 1.5rem;
}

.feature-row {
  display: grid;
  grid-template-rows: subgrid;
  grid-row: span 3;
}

@container (min-width: 48rem) {
  .feature-row {
    padding-inline: 1rem;
  }
}
```
<!-- END-GUIDE:container-subgrid -->

---

<!-- GUIDE:oklch-light-dark -->
## 6. `oklch-light-dark`: Sistemas de Color Perceptuales Nativos

- **Uso**: `color-scheme: light dark` con `oklch()`, `light-dark()` y `color-mix(in oklch, ...)`. Evita saturaciones iguales en claro y oscuro y prohíbe `#000`/`#fff` crudos.

```css
:root {
  color-scheme: light dark;
  --surface-paper: light-dark(oklch(0.972 0.007 245), oklch(0.165 0.014 250));
  --ink-primary: light-dark(oklch(0.195 0.018 255), oklch(0.942 0.008 245));
  --accent-primary: light-dark(oklch(0.515 0.195 28), oklch(0.675 0.175 28));
  --border-hairline: color-mix(in oklch, var(--ink-primary) 14%, var(--surface-paper));
}
```
<!-- END-GUIDE:oklch-light-dark -->

---

<!-- GUIDE:forms-validation -->
## 7. `forms-validation`: Formularios Autoajustables y Validación Tardía

- **Uso**: `field-sizing: content` elimina scripts de auto-altura en `<textarea>`; `:user-invalid` evita marcar errores antes de que el usuario termine de interactuar.

```css
textarea,
select {
  field-sizing: content;
}

:is(input, select, textarea):user-invalid {
  border-color: var(--status-danger);
}

:is(input, select, textarea):user-valid {
  border-color: var(--accent-primary);
}
```
<!-- END-GUIDE:forms-validation -->

---

<!-- GUIDE:inp-performance -->
## 8. `inp-performance`: LCP, INP, `content-visibility` y Accesibilidad

- **LCP del Hero**: Añade `fetchpriority="high"` y dimensiones explícitas (`width`, `height`) al visual principal del Hero. Nunca pongas `loading="lazy"` sobre el primer pliegue.
- **Secciones bajo el pliegue**: Usa `content-visibility: auto; contain-intrinsic-size: auto 700px;`.
- **INP bajo**: Cede al hilo principal en tareas largas con `await scheduler.yield()` (con fallback `setTimeout`).
- **Foco y accesibilidad**: Usa `:focus-visible`, `inert` en regiones ocultas y `@media (prefers-reduced-motion: reduce)`.

```html
<img src="hero.webp" alt="Consola de telemetría" width="1280" height="720" fetchpriority="high" decoding="async" />
```

```js
async function yieldToMain() {
  if ("scheduler" in globalThis && "yield" in globalThis.scheduler) {
    return globalThis.scheduler.yield();
  }
  return new Promise((resolve) => setTimeout(resolve, 0));
}
```
<!-- END-GUIDE:inp-performance -->
