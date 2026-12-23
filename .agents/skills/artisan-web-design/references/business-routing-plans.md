# Enrutamiento por Giro de Negocio, Posturas de Hero y 9 House Rules

Fusión operativa de `Leonxlnx/taste-skill` y `Nutlope/hallmark` para asignar presupuesto visual y estructura de página según el negocio real.

---

## 1. Matriz de Enrutamiento por Giro (`--kind`)

| Giro (`--kind`) | Tema por defecto | WebGL / Shaders | Restricción de contenido | Posturas de Hero recomendadas |
| :--- | :--- | :--- | :--- | :--- |
| **`software`** | `light` (o `dark` según arquetipo) | Permitido hasta 1 escena, máx. 4 contextos WebGL | **Obligatorio** mostrar interfaz real del producto en HTML/SVG vivo dentro del Hero o primer pliegue. | `product-anchor`, `split`, `ledge` |
| **`gaming`** | `dark` | Permitido hasta 1 shader/escena interactiva, máx. 4 contextos WebGL | Priorizar escena de gameplay, frame cinemático o HUD interactivo real; cero texto genérico. | `centred-stage`, `film-poster`, `collage`, `corridor` |
| **`tech`** | `dark` o `light` | Permitido hasta 1 escena/shader justificado, máx. 4 contextos WebGL | Anclar especificaciones técnicas verificadas y hardware/arquitectura real. | `product-anchor`, `corridor`, `centred-stage`, `ledge` |
| **`product`** | `light` obligatorio | **PROHIBIDO** (`HOUSE-8`) | Prohibido dark-mode por defecto y shaders. Priorizar materialidad, fotografía limpia y ficha técnica. | `split`, `triptych`, `ledge`, `centred-stage` |
| **`service`** | `light` obligatorio | **PROHIBIDO** (`HOUSE-8`) | Prohibido dark-mode por defecto y shaders. Enfoque editorial, alcance claro y prueba verificada. | `split`, `statement-type`, `photo-fullbleed` |
| **`place`** | `light` obligatorio | **PROHIBIDO** (`HOUSE-8`) | Prohibido dark-mode por defecto y shaders. Fotografía arquitectónica/documental y datos reales sin inventar direcciones ni teléfonos. | `place-editorial`, `photo-fullbleed`, `corridor` |

---

## 2. Catálogo de las 11 Posturas de Hero (Hallmark)

1. **`split`**: División asimétrica 50/50 o 45/55 entre titular/CTA y pieza visual principal.
2. **`centred-stage`**: Escenario centrado simétrico con pieza protagonista abajo del titular y CTA.
3. **`product-anchor`**: El producto en HTML real ancla la mitad inferior o lateral derecha del primer pliegue.
4. **`photo-fullbleed`**: Fotografía a sangre completa (`70%+` del viewport) con contraste legible para titular y CTA.
5. **`place-editorial`**: Composición editorial tranquila para lugares físicos: título sobrio, imagen documental y ubicación real.
6. **`collage`**: Composición modular de 2-3 planos visuales desfasados sin bordes de tarjeta repetidos.
7. **`statement-type`**: Titular tipográfico monumental ocupando la jerarquía principal sin adornos detrás.
8. **`triptych`**: Tres columnas verticales de proporción distinta dedicadas a piezas o vistas reales.
9. **`ledge`**: Banda superior de identidad y repisa inferior continua con especificaciones clave.
10. **`corridor`**: Flujo horizontal tipo galería o telemetría con ritmo constante y sin tarjetas anidadas.
11. **`film-poster`**: Encuadre vertical/cinematográfico de alto impacto con créditos discretos en el pie.

---

## 3. Las 9 House Rules (Inviolables)

1. **HOUSE-1 · Sin pies de foto (`<figcaption>`)**: Nunca coloques pies descriptivos bajo fotografías. Los créditos fotográficos van en una sola línea en el `<footer>`.
2. **HOUSE-2 · 1 pantalla = 1 sección (`1440x900`)**: Cada bloque narrativo debe respirar en su propia ventana (`min-block-size: 100dvh` en Hero) sin apilar módulos diminutos.
3. **HOUSE-3 · Simetría de márgenes**: Los bordes izquierdo y derecho del contenedor principal deben permanecer simétricos; nunca desplaces una columna contra el borde mientras la otra flota.
4. **HOUSE-4 · Presupuesto de palabras por ventana**: Máximo `60–80` palabras de prosa corrida por pantalla (`1440x900`), y máximo 2 bloques de texto antes del CTA del Hero.
5. **HOUSE-5 · Cero hechos inventados**: Prohibido inventar porcentajes (`+300%`), conteos de clientes (`10k+`), direcciones con número exterior o teléfonos que no figuren en `PRODUCT.md`.
6. **HOUSE-6 · Micro-interacciones medidas**: Hover de botones con elevación máxima de `-2px` (`translateY(-2px)`); zoom en fotografías máximo `1.02`; respetar siempre `prefers-reduced-motion: reduce`.
7. **HOUSE-7 · Cero overflow horizontal**: `html, body { overflow-x: clip; }`, uso de `100dvh`/`100svh` en lugar de `100vh` y cero `100vw` desprotegidos.
8. **HOUSE-8 · Presupuesto de efectos por giro**: `place`, `service` y `product` tienen prohibidos WebGL, shaders y dark-mode por defecto; `software`, `tech` y `gaming` permiten hasta 1 shader/escena (máx. 4 contextos WebGL).
9. **HOUSE-9 · Construcción Hero-First**: Construir y validar primero el Hero completo a `1280x800` antes de ensamblar el resto de secciones.
