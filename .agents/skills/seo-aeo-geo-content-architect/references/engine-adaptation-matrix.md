# Matriz de Adaptación por Motor, `robots.txt` y `/llms.txt`

Guía de calibración para ajustar contenido, renderizado SSR y gobernanza de rastreadores según los motores de búsqueda y LLMs objetivo.

---

## 1. Matriz Completa de Adaptación por Motor

| Motor / Plataforma | Mecanismo de Recuperación | Rol del Schema JSON-LD | Uso de `/llms.txt` | Palancas Críticas de Optimización |
| :--- | :--- | :--- | :--- | :--- |
| **Google AI Overviews / Gemini** | RAG sobre el índice orgánico de Google + *Query Fan-Out* en subconsultas derivadas | Recomendado para Rich Snippets, anclaje de entidades y `SpeakableSpecification` | No utiliza `/llms.txt` | Cobertura exhaustiva de subconsultas (*Query Fan-Out*), alta Ganancia de Información, E-E-A-T 2.0 estricto y coocurrencia de marca en terceros. |
| **ChatGPT (OpenAI)** | Rastreo mediante `OAI-SearchBot` con extracción directa de texto plano y bloques JSON-LD | Muy recomendado (`Article`, `FAQPage`, `Person`, `Organization`) | Positivo / opcional como mapa curado de exploración | Bloques *Answer-First* (40–60 palabras) al inicio de cada sección, estadísticas con fuentes primarias atribuidas y HTML completo servido en SSR. |
| **Perplexity AI** | Indexación y recuperación en tiempo real mediante `PerplexityBot` | Crítico (alta sensibilidad a `dateModified` y metadatos de autoría) | Positivo (lo indexa con alta frecuencia) | Alta densidad de datos cuantitativos verificables, fechas ISO visibles de última actualización y citas textuales atribuidas con cargo. |
| **Claude y Agentes Web** | Rastreo vía `Claude-SearchBot` / `ClaudeBot` e inspección directa del árbol DOM | Muy recomendado (lectura directa del `<script type="application/ld+json">` empotrado) | Recomendado (estándar habitual en flujos agénticos) | HTML semántico limpio (`<p>`, `<ul>`, `<ol>`, `<table>`, `<dl>`), tablas comparativas nativas y ausencia total de JS bloqueante o pop-ups intrusivos. |

---

## 2. Reglas de Gobernanza en `robots.txt`

Asegura acceso explícito (`Allow: /`) para bots de búsqueda tradicional y recuperación generativa/agéntica:

```text
User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Bingbot
Allow: /

Sitemap: https://ejemplo.com/sitemap.xml
```

---

## 4. Políticas de Visibilidad Seleccionables (v1.1.0 · `--visibility-policy`)
- **`public-growth`**: Indexación completa + JSON-LD `@graph` + `/llms.txt`.
- **`selective-ai`**: Permite `Googlebot` y `Bingbot` (`Allow: /`), bloqueando bots de entrenamiento/scraping IA (`GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended`, `Bytespider` o `--block-ai-bots`).
- **`private-noindex`**: Para Dashboards privados, SaaS detrás de login o intranets. Exige `<meta name="robots" content="noindex, nofollow">` / `X-Robots-Tag: noindex`, `User-agent: * / Disallow: /` y bloquea la existencia de `/llms.txt` público.
