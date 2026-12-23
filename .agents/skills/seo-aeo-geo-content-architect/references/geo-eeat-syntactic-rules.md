# Reglas GEO-bench, Cortafuegos Sintáctico y Blindaje E-E-A-T 2.0

Referencia operativa de redacción factual, autocontención RAG, filtro YMYL y comprobación sintáctica auditada por `scripts/seo_geo_aeo_engine.py --lint`.

---

## 1. Las 5 Intervenciones Empíricas GEO-bench (+40% Probabilidad de Citación)

1. **Sustitución Cuantitativa**: Cambia afirmaciones vagas (*"mejora significativamente la velocidad"*) por porcentajes exactos, rangos numéricos, tamaño de muestra (`n=...`) y año (`2024–2026`).
2. **Atribución Explícita de Fuentes Primarias**: Nombra la fuente dentro del texto (*"Según el informe..."*, *"De acuerdo con datos de..."*) junto con enlace directo al estudio original.
3. **Inclusión de Citas de Expertos (*Quotation Addition*)**: Añade citas textuales entrecomilladas atribuidas a un especialista con nombre completo, cargo e institución.
4. **Densidad de Terminología Técnica (Cero Keyword Stuffing)**: La repetición mecánica de la keyword exacta degrada la puntuación en motores generativos hasta en un 80%. Emplea vocabulario técnico preciso, entidades relacionadas y términos LSI naturales.
5. **Auditoría de Ganancia de Información (*Information Gain*)**: Incluye al menos **dos pepitas informativas inéditas** ausentes en el Top-5 de resultados (datos propios, tablas comparativas con criterios nuevos, análisis de fallos operativos reales o casos de campo).

---

## 2. Cortafuegos Sintáctico y Autocontención RAG (`300–500` palabras)

Cada sección `<h2>` se evalúa como un chunk autónomo para recuperación vectorial:

### Lista Negra de Aperturas Dilatorias
Prohibido iniciar secciones o párrafos con:
- `"Como se analizó anteriormente"`
- `"En el mundo actual"`
- `"Hoy en día"`
- `"Esta es una pregunta compleja que depende de múltiples factores"`
- `"En este artículo veremos"`
- `"Cabe destacar que"`

### Prohibición de Tono Promocional en Definiciones AEO
El primer párrafo (`40–60` palabras) bajo un encabezado interrogativo debe mantener tono enciclopédico y neutral. Prohibido abrirlo con:
- `"Nuestra empresa"`
- `"Somos líderes"`
- `"El mejor servicio del mercado"`

### Eliminación de Pronombres Ambiguos
En chunks RAG aislados, los pronombres sin referente rompen la comprensión semántica. Prohibido abrir párrafos con:
- `"Esto permite..."` -> Reemplazar por `"El validador JSON-LD permite..."`
- `"La herramienta funciona..."` -> Reemplazar por `"Sentinel Audit Engine funciona..."`
- `"Dicho proceso..."` -> Reemplazar por `"El chunking semántico de 300 a 500 palabras..."`

---

## 3. Protocolo de Filtro YMYL y Checklist E-E-A-T 2.0

### Clasificación YMYL (*Your Money or Your Life*)
Aplica rigor máximo si el contenido aborda:
- Salud y medicina
- Finanzas, impuestos o inversión
- Marco legal y regulatorio
- Ciberseguridad B2B o infraestructura crítica

### Checklist E-E-A-T 2.0
- [ ] **Experience**: Incluye observaciones reales de campo, errores detectados en producción y marcadores visuales explícitos (`[Insertar captura de pantalla de ... con atributo alt="..."]`).
- [ ] **Expertise**: Caja de Autor (*Author Box*) con nombre completo, cargo, años/ámbito de práctica y credenciales verificables.
- [ ] **Authoritativeness**: Coincidencia exacta de entidad entre HTML visible, JSON-LD (`Person` + `Organization`) y perfiles externos (`sameAs`).
- [ ] **Trustworthiness**: Cero métricas inventadas; toda cifra tiene fuente citada o marcador verificable explícito cuando el cliente aún no aporta el dato.
