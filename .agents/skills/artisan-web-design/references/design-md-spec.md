# Especificación de Contratos `DESIGN.md` (9 Secciones) y `PRODUCT.md`

Basado en `VoltAgent/awesome-design-md` y `pbakaus/impeccable`. Ambos contratos se generan en la raíz del proyecto mediante:

```bash
python3 scripts/design_engine.py --init-contracts --archetype <archetype_id> --kind <kind> --primary-action "<CTA>"
```

---

## 1. Separación de Responsabilidades

- **`PRODUCT.md`** (Verdad del negocio): Audiencia, propuesta de valor real, voz y tono anti-IA, acción primaria (CTA), listado de hechos/métricas verificadas y lista de afirmaciones prohibidas.
- **`DESIGN.md`** (Sistema visual y técnico): Traduce la dirección de arte elegida en 9 secciones deterministas que cualquier agente o desarrollador puede ejecutar sin ambigüedad.

---

## 2. Las 9 Secciones Canónicas de `DESIGN.md`

1. **Identidad, Arquetipo y Postura de Hero**: `archetype_id`, giro (`--kind`), inspiración material, postura de Hero y presupuesto de efectos (`HOUSE-8`).
2. **Sistema de Color (`OKLCH` + `light-dark()`)**: Tokens semánticos (`--surface-paper`, `--surface-elevated`, `--ink-primary`, `--ink-muted`, `--accent-primary`, `--border-hairline`) con `chroma >= 0.005` y prohibición de `#000`/`#fff`.
3. **Sistema Tipográfico**: Familias `--font-display`, `--font-body`, `--font-mono`, escala fluida con `clamp()`, `text-wrap: balance` en titulares y `text-wrap: pretty` en prosa.
4. **Geometría, Retícula y Ritmo Espacial**: Ancho máximo, márgenes simétricos (`--gutter-inline`), regla `1 pantalla = 1 sección` (`100dvh`) y `overflow-x: clip`.
5. **Superficies, Profundidad y Bordes**: Diferencia tonal en `oklch()` en lugar de sombras pesadas o tarjetas anidadas; filetes de `1px`.
6. **Componentes y APIs Nativas de Plataforma Web**: Uso obligatorio de `<dialog>`, `popover` + Invoker Commands, `<details name>` + `::details-content`, CSS Anchor Positioning, `@container` + `subgrid`, `field-sizing: content` y `:user-invalid`.
7. **Movimiento, Transiciones y Presupuesto de Efectos**: `@starting-style` + `transition-behavior: allow-discrete`, `interpolate-size: allow-keywords`, View Transitions medidas, límites por giro y `prefers-reduced-motion: reduce`.
8. **Rendimiento, LCP/INP y Accesibilidad**: `fetchpriority="high"` en Hero, `content-visibility: auto` bajo el pliegue, `scheduler.yield()`, `:focus-visible` e `inert`.
9. **Cortafuegos Anti-Slop, 19 Señales y Sello Pre-Emisión**: Referencia al sello `P-H-E-S-R-V`, compuertas `FLOOR`/`REFLEX` activas y lista negra de copywriting.
