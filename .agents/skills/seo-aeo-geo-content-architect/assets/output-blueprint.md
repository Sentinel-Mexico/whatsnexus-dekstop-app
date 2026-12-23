# Plantilla de Salida Estándar (4 Bloques Obligatorios)

Usa exactamente esta estructura en toda entrega de contenido generada con `seo-aeo-geo-content-architect`:

---

## Bloque 1: Ficha Estratégica y Metadatos

- **Intención de búsqueda principal**: `<informacional | comparativa | transaccional | navegacional>`
- **Query Fan-Out (subconsultas cubiertas)**:
  1. `<subconsulta 1>`
  2. `<subconsulta 2>`
  3. `<subconsulta 3>`
- **Title Tag** (`<N>` caracteres, `< 60`): `<Título con número o power word>`
- **Meta Description** (`<N>` caracteres, `140–155`): `<Propuesta de valor + keyword + CTA>`
- **Slug / URL**: `/<nivel-1>/<slug-corto>`
- **Última actualización visible**: `YYYY-MM-DD`

| Enlace Interno Sugerido | Tipo (Pilar / Satélite / Servicio) | Anchor Text Semántico | URL Destino |
| :--- | :--- | :--- | :--- |
| `<1>` | Pilar | `<anchor descriptivo>` | `/<pilar>` |
| `<2>` | Satélite | `<anchor descriptivo>` | `/<satelite-1>` |
| `<3>` | Servicio / Caso | `<anchor descriptivo>` | `/<servicio>` |

---

## Bloque 2: Cuerpo del Contenido (SEO + AEO + GEO)

```markdown
# <Título H1 único centrado en entidad/intención>

**Última actualización:** YYYY-MM-DD

> **TL;DR (60–90 palabras):** <4 oraciones: Definición -> Importancia -> Dato clave con fuente -> Conclusión operativa.>

## ¿<Pregunta explícita en lenguaje natural 1>?

<Párrafo Answer-First de 40 a 60 palabras en tono enciclopédico, voz activa y cero aperturas dilatorias.>

1. <Paso o criterio 1 en lista ordenada o tabla HTML nativa>
2. <Paso o criterio 2>

<Evidencia empírica: estadística con año y muestra, atribución "Según...", cita textual con nombre y cargo, y condiciones/excepciones técnicas hasta completar 300–500 palabras autocontenidas.>

[Insertar captura de pantalla de <evidencia real> con atributo alt="<descripción técnica>"]

## Preguntas frecuentes

### ¿<Pregunta FAQ 1>?
<Respuesta en texto plano idéntica palabra por palabra al nodo FAQPage del JSON-LD.>

## Sobre el autor
**<Nombre completo>** — <Cargo>, <Credenciales verificables>. [Perfil verificado](https://ejemplo.com/autor)
```

---

## Bloque 3: Activos Multimodales Recomendados

| Activo | Nombre de archivo sugerido | Atributo `alt` semántico | Pie / Caption | Directriz OCR |
| :--- | :--- | :--- | :--- | :--- |
| Diagrama / Tabla | `arquitectura-ejemplo-2026.webp` | `<descripción precisa de entidad y flujo>` | `<resumen factual corto>` | Alto contraste, tipografía sans-serif legible, cero texto decorativo superpuesto. |

---

## Bloque 4: Código JSON-LD Listo para Producción + Nota de Gobernanza

- Bloque `<script type="application/ld+json">` validado con `python3 scripts/seo_geo_aeo_engine.py --validate-schema --file <ruta>`.
- Confirmación de `Allow: /` en `robots.txt` para `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `ClaudeBot`, `Googlebot`, `Google-Extended` y `Bingbot`.
- Entrada propuesta para `/llms.txt`.
