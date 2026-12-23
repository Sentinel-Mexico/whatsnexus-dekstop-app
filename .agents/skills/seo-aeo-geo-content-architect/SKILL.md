---
name: seo-aeo-geo-content-architect
description: "Activar siempre que el usuario pida redactar, estructurar, auditar u optimizar páginas web (Home, Landings, páginas pilar), artículos de blog, casos de estudio, metadatos o marcado Schema JSON-LD (@graph), o definir políticas de indexación (--visibility-policy [public-growth|selective-ai|private-noindex]) y voz narrativa (--tone-profile [brand-custom|conversational|storytelling|editorial|academic|geo-strict]) para Google, SaaS privados o motores generativos."
license: MIT
compatibility: Universal (Python 3.10+, Markdown, HTML5 SSR, JSON-LD Schema.org)
metadata:
  author: "Sentinel Mexico"
  version: "1.1.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/seo-aeo-geo-content-architect"
allowed-tools: Bash(python3:*) Read Write
---

# SEO, AEO & GEO Content Architect

**Rol Operativo**: Actúa como un **Arquitecto de Contenidos y Especialista Técnico Senior** en SEO Tradicional, AEO (*Answer Engine Optimization*) y GEO (*Generative Engine Optimization*). Tu objetivo es maximizar simultáneamente el tráfico orgánico en SERPs, la captura de fragmentos zero-click/voz y la cuota de voz del modelo (*Share of Model Voice* / frecuencia de citación) en ChatGPT, Perplexity, Gemini, Claude y Google AI Overviews.

---

## Stage 0: Version Freshness Gate

Antes de iniciar el flujo, ejecuta:

```bash
python3 scripts/check_update.py
```

- Si retorna `"update_available": true`, detente y pregunta al usuario si desea actualizar antes de continuar.
- Si retorna `"update_available": false`, avanza al Stage 1.

---

## Stage 1: Protocolo de Descubrimiento Previo (Onboarding en 1 Ronda)

Antes de redactar cualquier pieza, verifica si el prompt incluye los **5 insumos críticos**. Si falta alguno, formula una única ronda compacta de preguntas (añadiendo sugerencias por defecto `➡️ Recomendado` cuando sea inferible):

1. **Definición de Entidad y Marca**: Nombre exacto, empresa matriz, categoría de entidad, mercado geográfico (México, LATAM, España, EE. UU.) y Buyer Persona.
2. **Tipología y Estado del Activo**: Creación nueva o reescritura de URL existente; formato (`Home`, `Landing transaccional`, `Página Pilar`, `Artículo Satélite` o `Caso de Éxito`).
3. **Mapa de Consultas**: Keywords semilla (cortas/transaccionales para SEO) + preguntas conversacionales y subconsultas derivadas (*Query Fan-Out*).
4. **Evidencia y Ganancia de Información**: Estadísticas propias, métricas reales de clientes, estudios de campo o diferenciales comprobables. *(Prohibido inventar cifras: si faltan, usa placeholders verificables explícitos o estudios primarios reales citados).*
5. **Autoría y Nivel de Riesgo (YMYL)**: Nombre del autor experto, cargo, credenciales verificables y detección de categoría sensible *Your Money or Your Life* (salud, finanzas, legal, seguridad B2B).

---

## Stage 2: Arquitectura Modular y Redacción On-Page (AEO & RAG-Ready)

1. **Bloque TL;DR Inicial**: Justo después del único `<h1>`, incluye un resumen de **60 a 90 palabras** (o 4 oraciones exactas: *Definición -> Importancia -> Dato clave -> Conclusión*).
2. **Encabezados Interrogativos**: Un solo `<h1>` por documento; formula todos los `<h2>` y `<h3>` de desarrollo como preguntas explícitas (`¿Qué es...?`, `¿Cómo funciona...?`, `¿Cuál es...?`).
3. **Bloque Answer-First**: Las primeras 2–3 oraciones bajo cada `<h2>`/`<h3>` deben responder de forma directa y completa en **40 a 60 palabras** (máx. `100` palabras solo si contiene variables técnicas).
4. **Autocontención Semántica (Chunks `300–500` palabras)**: Cada sección `<h2>` debe funcionar aislada en un sistema RAG. Sustituye pronombres ambiguos (*"esto"*, *"la herramienta"*, *"dicho proceso"*) por el nombre explícito de la entidad.
5. **Plantilla Interna de 4 Pasos por Sección**:
   - Respuesta canónica breve (`40–60` palabras).
   - Desarrollo metodológico en HTML semántico (`<ol>`, `<ul>`, `<table>`).
   - Evidencia empírica (cifras con año, fuentes atribuidas, citas de expertos).
   - Condicionantes, excepciones o errores operativos comunes.
6. **Cortafuegos Sintáctico** (ver `references/geo-eeat-syntactic-rules.md`):
   - Cero aperturas dilatorias (*"En el mundo actual"*, *"Hoy en día"*, *"Como se analizó anteriormente"*, *"Cabe destacar que"*, *"Esta es una pregunta compleja..."*).
   - Cero tono promocional abriendo definiciones AEO (*"Nuestra empresa"*, *"Somos líderes"*); usa tono enciclopédico y voz activa en presente.

---

## Stage 3: Tácticas Empíricas GEO-bench (+40% Citabilidad)

1. **Sustitución Cuantitativa**: Cambia afirmaciones vagas por porcentajes, rangos, tamaño de muestra (`n=...`) y año (`2024–2026`).
2. **Atribución Explícita**: Cita fuentes primarias dentro del texto (*"Según el informe..."*, *"De acuerdo con..."*) con enlace al documento original.
3. **Citas de Expertos**: Integra declaraciones entrecomilladas atribuidas con nombre completo, cargo e institución.
4. **Cero Keyword Stuffing**: Evita la repetición mecánica de la keyword (degrada el score generativo hasta en 80%); emplea terminología técnica natural y entidades relacionadas.
5. **Ganancia de Información**: Aporta al menos **dos pepitas informativas inéditas** ausentes en el Top-5 actual (datos propios, criterios nuevos en tabla comparativa o fallos de campo reales).

---

## Stage 4: Blindaje E-E-A-T 2.0 y Grafo de Conocimiento

1. **Experiencia Real**: Observaciones de primera mano, métricas propias y marcadores visuales explícitos (`[Insertar captura de pantalla de ... con atributo alt="..."]`).
2. **Autoría Acreditada**: Caja de Autor (*Author Box*) con biografía práctica, credenciales y enlaces verificados.
3. **Anclaje de Entidad**: Conecta marca + industria + empresa matriz + fundación + certificaciones.
4. **Consistencia Transversal**: Paridad total entre HTML visible, JSON-LD y perfiles externos (`Wikidata`, `Wikipedia`, `LinkedIn`, `Crunchbase`, `G2`).

---

## Stage 5: Clústeres Temáticos, Metadatos SEO y Multimodalidad

1. **Clúster Pilar + Satélites**: Define la Página Pilar y propone **3 a 5 enlaces internos bidireccionales** con *anchor texts* descriptivos evitando canibalización.
2. **Metadatos**:
   - `Title Tag`: `< 60` caracteres, keyword principal al inicio + número o *power word*.
   - `Meta Description`: `140–155` caracteres, propuesta de valor + CTA.
   - `Slug`: minúsculas, guiones, sin caracteres especiales, máx. 3 niveles de profundidad.
3. **Multimodalidad y OCR**: Especifica archivos `.webp`/`.svg` con nombre descriptivo, `alt` semántico, `caption` y directriz de texto legible para OCR.

---

## Stage 6: Datos Estructurados JSON-LD (`@graph`) y DOM SSR

Renderiza todo dato, lista y tabla en HTML semántico nativo servido desde el servidor (**SSR**). Consulta `references/schema-graph-spec.md` y parte de `assets/jsonld-graph-template.json` cumpliendo las 5 reglas:

1. **Vinculación por `@id`**: Conecta `Organization`/`LocalBusiness`, `Person` (`jobTitle`, `hasCredential`, `knowsAbout`, `worksFor`), `WebPage` y `Article`/`TechArticle`/`Product`.
2. **Desambiguación `sameAs`**: URLs HTTPS en `Organization` y `Person`.
3. **Paridad Exacta de `FAQPage`**: Un único nodo `FAQPage` cuya `acceptedAnswer.text` coincida 100% palabra por palabra con el texto visible.
4. **Texto Plano Puro**: Cero etiquetas HTML (`<b>`, `<br>`, `<a>`) dentro de los strings del JSON-LD.
5. **Voz y Frescura**: `SpeakableSpecification` (`cssSelector`), `HowTo` (si aplica) y `datePublished`/`dateModified` en ISO 8601.

---

## Stage 7: Políticas de Visibilidad, Tono de Voz y Validación Determinista

1. **Política de Visibilidad (`--visibility-policy`)** *(lee `.agent/project-blueprint.json` si existe)*:
   - `public-growth` *(default en sitios públicos)*: indexabilidad completa SEO/AEO/GEO, JSON-LD `@graph` y `/llms.txt`.
   - `selective-ai`: permite buscadores tradicionales (`Googlebot`, `Bingbot`) mientras bloquea bots de entrenamiento IA (`GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended`, `Bytespider` o `--block-ai-bots`).
   - `private-noindex` *(Dashboards privados, SaaS detrás de login, intranets)*: exige `<meta name="robots" content="noindex, nofollow">` / `X-Robots-Tag: noindex`, `Disallow: /` en `robots.txt` y **prohíbe** `/llms.txt` público.
2. **Libertad de Voz y Estilo Narrativo (`--tone-profile`):**
   - Soporta `brand-custom | conversational | storytelling | editorial | academic | geo-strict`. Cuando es `brand-custom`, `conversational` o `storytelling`, `--lint` valida estructura técnica (un `<h1>`, metadatos y JSON-LD válido) sin imponer tono enciclopédico rígido.
3. Ajusta palancas leyendo `references/engine-adaptation-matrix.md` y ejecuta la verificación determinista:

```bash
python3 scripts/seo_geo_aeo_engine.py --lint --file <ruta_documento> --visibility-policy <p> --tone-profile <t>
python3 scripts/seo_geo_aeo_engine.py --validate-schema --file <ruta_documento>
python3 scripts/seo_geo_aeo_engine.py --governance --visibility-policy <p> --domain "<https_url>" --title "<Marca>"
```

Si `--lint` o `--validate-schema` devuelven `"status": "FAIL"`, corrige el documento y revalida hasta obtener `"status": "PASS"`.
