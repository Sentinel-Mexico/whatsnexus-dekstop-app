# Matriz de Compuertas, Sloplint y Cortafuegos de las 19 Señales Anti-IA

Este documento define las reglas auditadas por `scripts/design_engine.py --lint` y el estándar de calidad visual/copywriting de `artisan-web-design`.

---

## 1. Crítica Pre-Emisión (`P-H-E-S-R-V`)

Antes de escribir HTML/CSS final, evalúa el diseño de `1` a `5` en seis dimensiones. **Ninguna puede ser menor a `3`**:

| Dimensión | Significado | Pregunta de control |
| :--- | :--- | :--- |
| **P — Philosophy** | Coherencia conceptual | ¿Responde al giro del negocio sin adornos prestados? |
| **H — Hierarchy** | Jerarquía visual | ¿El ojo encuentra H1, subtítulo, CTA y ancla visual sin ruido? |
| **E — Execution** | Precisión técnica | ¿Usa `@layer`, `oklch()`, APIs nativas y cero overflow? |
| **S — Specificity** | Contenido específico | ¿Reemplazó métricas genéricas por realidad verificada en `PRODUCT.md`? |
| **R — Restraint** | Contención estética | ¿Eliminó tarjetas redundantes, glows y micro-badges de relleno? |
| **V — Variety** | Originalidad en el historial | ¿Difiere en arquetipo, postura de Hero y display font de los últimos 3 proyectos? |

Sello obligatorio en el primer comentario del CSS principal:

```css
/* Artisan · pre-emit critique: P5 H4 E5 S4 R5 V4 · weakest: S, replaced generic metrics with live interactive product frame */
```

---

## 2. Cortafuegos de las 19 Señales Anti-IA

| # | Categoría | Señal delatora | ID en Sloplint | Reemplazo obligatorio |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Visual | Flechas (`→`, `->`, `&rarr;`, SVG) en múltiples botones | `GATE-BTN-ARROWS` | Verbo directo en el botón (`Explorar catálogo`, `Crear cuenta`). |
| **2** | Copy | Puntitos medios separando palabras (`Rápido · Seguro · Escalable`) | `GATE-COPY-MIDDOTS` | Una frase clara con sujeto y verbo. |
| **3** | Tipografía | Antetítulos / *eyebrows* en mayúsculas (`<=15px`, `letter-spacing > 0.03em`) sobre cada `h2`/`h3` | `GATE-54/67` | Dejar respirar al encabezado directamente sin etiqueta superior repetitiva. |
| **4** | Visual | Fondo crema/beige por defecto (`L >= 90, hue 55-105`) + Serif + terracota no pedido | `GATE-65` | Paleta OKLCH del arquetipo sorteado (`chroma >= 0.005`, tonos fríos o minerales según giro). |
| **5** | Tipografía | Una palabra suelta en cursiva o color distinto (`<em>`, `<i>`, `<span>`) dentro de `h1`/`h2` | `GATE-38I` | Peso y tono uniformes en el titular o quiebre tipográfico por línea completa. |
| **6** | Visual | Emoji `✨` o iconos SVG de estrellitas (`sparkle`, `magic-wand`, `ai-stars`) | `GATE-ICON-SPARKLE` | Iconografía técnica sobria o ausencia de icono si el texto basta. |
| **7** | Layout | Todo metido en tarjetas o tarjetas anidadas (`.card` dentro de `.card`) | `GATE-4` | Secciones abiertas sobre el papel, filetes `1px` y `subgrid` sin cajas redundantes. |
| **8** | Copy | Léxico «silencioso» (`silencioso`, `silenciosamente`, `quietly`, `sin esfuerzo`, `effortless`, `seamlessly`, `revoluciona`) | `GATE-COPY-CLICHE` | Describir el mecanismo concreto y observable del producto. |
| **9** | Layout | Secciones numeradas `01`, `02`, `03` con verbos genéricos (`Conecta`, `Automatiza`, `Escala`) | `GATE-NUMBERED-STEPS` | Secuencia narrativa real, tabla comparativa o demo interactiva. |
| **10** | Visual | Punto verde parpadeante (`animate-ping`, `pulse`, `status-dot`) con `"Disponible ahora"` | `GATE-BLINK-DOT` | Estado estático y factual únicamente si existe telemetría real. |
| **11** | Visual | Resplandores borrosos (`filter: blur` grande) o gradientes púrpura-azul tras el Hero | `GATE-29/2A` | Contraste limpio de superficie, textura física o fotografía real. |
| **12** | Tipografía | Fuentes Display quemadas (`Instrument Serif`, `Inter`, `Roboto`, `Open Sans`, `Poppins`, `Lato`, `Playfair Display`, `system-ui`) | `GATE-1/1B` | Tipografías curadas en `assets/archetypes.json`. |
| **13** | Visual | Bordes izquierdos gruesos de color (`border-left >= 3px`) en tarjetas o callouts | `GATE-3B` | Borde superior fino `1px` o filete discreto sin emoji `💡`. |
| **14** | Layout | Fila simétrica de 3 tarjetas con icono en caja/círculo arriba + título corto (`Rápido`, `Seguro`, `Fácil`) | `GATE-3A` | Retícula asimétrica o tabla técnica de capacidades verificables. |
| **15** | Visual | Píldora (`border-radius: 9999px`) encima del `h1` (`"Nuevo"`, `"v2.0"`, `"Ya disponible"`, `"Beta"`) | `GATE-HERO-PILL` | Arrancar directo con el `h1` y su contexto inmediato. |
| **16** | Copy | Adjetivo «real» de relleno (`"Resultados reales"`, `"Impacto real"`, `"para equipos reales"`) | `GATE-COPY-CLICHE` | Nombrar el resultado exacto o eliminar el adjetivo vacío. |
| **17** | Copy | Estadísticas inventadas sin fuente en `PRODUCT.md` (`+300%`, `10k+`, `99.9%`, `10x`) | `GATE-FAKE-STATS` | Solo cifras documentadas y verificadas en `PRODUCT.md`. |
| **18** | Copy | Frases telegráficas de dos palabras separadas por punto (`"Piensa rápido. Construye mejor."`) | `GATE-TWO-WORD-SLOGAN` | Titular con proposición específica y humana. |
| **19** | Movimiento | Fundidos genéricos iguales (`fade-in + translateY`) al hacer scroll en todas las secciones | `GATE-SCROLL-FADE` | Animar solo entradas/salidas puntuales de UI o momentos narrativos en `tech/software/gaming`. |

---

## 3. Niveles de Compuertas (`FLOOR`, `REFLEX`, `FINISH`, `MODERN-WEB`)

### A. Compuertas `FLOOR` (Bloqueantes, código de salida 1, sin waiver)
Incluye todas las señales bloqueantes anteriores más:
- `GATE-7A`: `#000`, `#000000`, `#fff`, `#ffffff`, `black`, `white` crudos fuera de `:root`.
- `GATE-6A/34`: `100vh` en Hero (usar `100dvh`/`100svh`) o `100vw` sin `overflow-x: clip` en `html, body`.
- `GATE-58`: Más de ~80 palabras de prosa corrida por ventana (`1440x900`) o más de 2 bloques de texto antes del CTA del Hero.
- `HOUSE-1`: Uso de `<figcaption>` bajo imágenes (créditos en una sola línea en el `<footer>`).
- `HOUSE-8`: WebGL, shaders o dark-mode por defecto forzado en giros `place`, `service` o `product`.
- `STAMP-MISSING`: Ausencia del sello `/* Artisan · pre-emit critique: ... */` con calificaciones `>= 3`.

### B. Compuertas `REFLEX` (Bloquean salvo Waiver justificado)
- `GATE-1/1B` (Señal 12), `GATE-65` (Señal 4), `GATE-NUMBERED-STEPS` (Señal 9), `GATE-64` (uso de `monospace` como disfraz en navegación/etiquetas no técnicas) y `GATE-74` (clases stock de Tailwind como `indigo-500`, `violet-600`, `slate-900`, `amber-50` sin mapear a tokens semánticos OKLCH).

**Formato exacto de Waiver:**
```css
/* Artisan · waive GATE-65 · evidencia: brief del cliente solicita tono arena cálido · razón: identidad física de marca existente */
```

### C. Compuertas `FINISH` (Revisión humana / Playwright)
- **Gate 44b**: A `1280x800` deben verse sin scroll: `h1` (`text-wrap: balance`), subtítulo de 1 frase, CTA primario y foco visual principal con `fetchpriority="high"`.
- **1 pantalla = 1 sección (`1440x900`)**, bordes izquierdo/derecho simétricos y contraste WCAG AA (`>= 4.5:1` texto normal, `>= 3:1` grande).

### D. Compuertas `MODERN-WEB` (`legacy-scan`)
- `MWG-MODAL-LEGACY`, `MWG-ACCORDION-LEGACY`, `MWG-TOOLTIP-ANCHOR`, `MWG-DISCRETE-ANIM`, `MWG-SCROLL-JS`, `MWG-FORM-UX`, `MWG-LAYOUT-QUERY`, `MWG-LCP-PERF`, `MWG-A11Y-FOCUS`.
