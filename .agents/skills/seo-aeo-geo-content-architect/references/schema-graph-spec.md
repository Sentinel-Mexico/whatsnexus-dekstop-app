# Especificación del Grafo JSON-LD (`@graph`) y Accesibilidad DOM SSR

Manual técnico auditado por `scripts/seo_geo_aeo_engine.py --validate-schema`.

---

## 1. Accesibilidad Nativa en el Árbol DOM (SSR)

Todo contenido crítico, tabla comparativa, definición AEO o pregunta frecuente debe servirse en HTML semántico nativo desde el servidor (SSR):
- Párrafos y definiciones: `<p>`
- Pasos de procesos: `<ol>`
- Listas de requisitos: `<ul>`
- Comparativas técnicas: `<table>` con `<thead>`, `<tbody>`, `<th scope="col|row">`
- Glosarios: `<dl>`, `<dt>`, `<dd>`

Nunca ocultes información esencial dentro de imágenes sin tabla equivalente, PDFs aislados, `<canvas>`, `<iframe>` o pestañas que dependan exclusivamente de JavaScript del lado cliente.

---

## 2. Las 5 Leyes del Grafo JSON-LD (`@graph`)

1. **Estructura `@graph` y Vinculación Cruzada por `@id`**:
   Usa `@context: "https://schema.org"` y un arreglo `@graph` que conecte mediante `@id` estables:
   - `https://ejemplo.com/#organization` (`Organization` o `LocalBusiness`)
   - `https://ejemplo.com/#author` (`Person` con `jobTitle`, `hasCredential`, `knowsAbout`, `worksFor` -> `#organization`)
   - `https://ejemplo.com/ruta/#webpage` (`WebPage` con `isPartOf` / `about` / `mainEntity` / `speakable`)
   - `https://ejemplo.com/ruta/#article` (`Article` o `TechArticle` o `Product` con `author` -> `#author`, `publisher` -> `#organization`, `mainEntityOfPage` -> `#webpage`)
   - `https://ejemplo.com/ruta/#faq` (`FAQPage`)

2. **Desambiguación con `sameAs`**:
   Tanto `Organization` como `Person` deben declarar arreglos `sameAs` con URLs HTTPS válidas hacia entidades canónicas (Wikidata, Wikipedia, LinkedIn, GitHub oficial, Crunchbase o G2).

3. **Unicidad de `FAQPage` y Paridad 100% Exacta**:
   - Debe existir como máximo **un único nodo** `FAQPage` en `@graph`.
   - El campo `acceptedAnswer.text` de cada `Question` debe coincidir **100% palabra por palabra** con el texto visible de la sección FAQ en el HTML/Markdown.

4. **Texto Plano Puro en JSON (`PLAIN-TEXT-JSON`)**:
   Ninguna cadena dentro del bloque `<script type="application/ld+json">` puede contener etiquetas HTML (`<b>`, `<strong>`, `<br>`, `<p>`, `<a href=...>`).

5. **Señalización de Voz (`SpeakableSpecification`) y Frescura ISO 8601**:
   - Incluye `speakable` con `@type: "SpeakableSpecification"` y `cssSelector` apuntando a los bloques AEO iniciales (`.tldr-summary`, `.answer-first`) optimizados para lecturas de 20 a 30 segundos.
   - Si el contenido incluye tutoriales paso a paso, enlaza un nodo `HowTo` con `HowToStep`.
   - Declara `datePublished` y `dateModified` en formato ISO 8601 estricto (`YYYY-MM-DD` o `YYYY-MM-DDTHH:MM:SSZ`).
